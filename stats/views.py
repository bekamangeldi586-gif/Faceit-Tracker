from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse

import requests
from datetime import datetime, timedelta
from .models import EloHistory, Player
from .services import fetch_faceit_data, fetch_match_history, fetch_elo_history, fetch_player_stats, fetch_legacy_stats, fetch_cs2_detailed_stats, fetch_match_stats


@require_http_methods(['GET', 'POST'])
def player_search(request):
    if request.method == 'POST':
        nickname = request.POST.get('nickname', '').strip()
        if nickname:
            return redirect(reverse('stats:player_profile', kwargs={'nickname': nickname}))
    return render(request, 'stats/player_profile.html', {'player': None, 'error': None})


def player_profile(request, nickname):
    error = None
    player_data = None
    verified = None
    json_url = None
    match_history_json_url = None

    try:
        faceit_data = fetch_faceit_data(nickname)
        player_id = faceit_data.get('player_id')
        skill_level = faceit_data.get('games', {}).get('cs2', {}).get('skill_level')
        faceit_url = faceit_data.get('faceit_url') or f'https://www.faceit.com/en/players/{faceit_data.get("nickname", nickname)}'
        faceit_url = faceit_url.replace('{lang}', 'en')
        verified = faceit_data.get('verified', False)

        if player_id:
            try:
                match_history_data = fetch_match_history(player_id, limit=30)
                history = match_history_data.get('items', [])
                
                # Fetch ELO history first to match with matches
                elo_history_data = {}
                try:
                    elo_history_raw_data = fetch_elo_history(player_id, limit=30)
                    elo_history_items = elo_history_raw_data.get('items', [])
                    # Create a map of match ID to ELO change
                    for elo_item in elo_history_items:
                        match_id = elo_item.get('match_id')
                        if match_id:
                            elo_history_data[match_id] = elo_item.get('elo_change', 0)
                except RuntimeError:
                    elo_history_data = {}
                
                # Fetch detailed CS2 stats
                detailed_stats = {}
                try:
                    cs2_stats_data = fetch_cs2_detailed_stats(player_id, limit=30)
                    cs2_items = cs2_stats_data.get('items', [])
                    # Create a map of Match Id to detailed stats
                    for stat_item in cs2_items:
                        match_id = stat_item.get('stats', {}).get('Match Id')
                        if match_id:
                            detailed_stats[match_id] = stat_item.get('stats', {})
                except RuntimeError:
                    detailed_stats = {}
                
                for match in history:
                    match['faceit_url'] = match['faceit_url'].replace('{lang}', 'en')
                    match['started_at'] = datetime.fromtimestamp(match['started_at'])
                    # Determine if this is a win for the player
                    player_faction = None
                    player_stats_data = {}
                    for faction_name, faction_data in match['teams'].items():
                        roster = faction_data.get('players', [])
                        for player in roster:
                            if player.get('player_id') == player_id:
                                player_faction = faction_name
                                # Extract player stats from the match
                                player_stats_data = player.get('player_stats', {})
                                break
                    
                    # Get detailed stats for this match
                    match_id = match.get('match_id')
                    detailed_match_stats = detailed_stats.get(match_id, {})
                    
                    # Get ELO change for this match
                    elo_change = elo_history_data.get(match_id, 0)
                    
                    # Add formatted player stats
                    match['player_stats'] = {
                        'kd_ratio': detailed_match_stats.get('K/D Ratio', player_stats_data.get('K/D Ratio', player_stats_data.get('K/d Ratio', '-'))),
                        'hs_percent': detailed_match_stats.get('Headshots %', player_stats_data.get('HS %', player_stats_data.get('HS%', '-'))),
                        'kills': detailed_match_stats.get('Kills', player_stats_data.get('Kills', '-')),
                        'deaths': detailed_match_stats.get('Deaths', player_stats_data.get('Deaths', '-')),
                        'assists': detailed_match_stats.get('Assists', player_stats_data.get('Assists', '-')),
                        'adr': detailed_match_stats.get('ADR', '-'),
                        'damage': detailed_match_stats.get('Damage', '-'),
                    }
                    match['elo_change'] = elo_change
                    
                    winner = match['results'].get('winner')
                    if player_faction and winner:
                        match['is_win'] = winner == player_faction
                    elif player_faction:
                        # Fallback to score if winner is not available
                        score = match['results'].get('score', {})
                        faction1_score = score.get('faction1', 0)
                        faction2_score = score.get('faction2', 0)
                        if player_faction == 'faction1':
                            match['is_win'] = faction1_score > faction2_score
                        elif player_faction == 'faction2':
                            match['is_win'] = faction2_score > faction1_score
                        else:
                            match['is_win'] = None
                    else:
                        match['is_win'] = None
            except RuntimeError:
                history = []
        else:
            history = []

        # Fetch ELO history for summary stats
        elo_history = []
        if player_id:
            try:
                elo_history_data = fetch_elo_history(player_id, limit=30)
                elo_history = elo_history_data.get('items', [])
                for item in elo_history:
                    item['started_at'] = datetime.fromtimestamp(item['started_at'])
            except RuntimeError:
                elo_history = []

        # Fetch player stats
        player_stats = {}
        if player_id:
            try:
                player_stats = fetch_player_stats(player_id)
            except RuntimeError:
                player_stats = {}

        # Fetch legacy CS:GO stats
        legacy_stats = {}
        if player_id:
            try:
                legacy_stats = fetch_legacy_stats(player_id)
            except RuntimeError:
                legacy_stats = {}

        # Calculate won and lost ELO
        won_elo = sum(item['elo_change'] for item in elo_history if item['elo_change'] > 0)
        lost_elo = abs(sum(item['elo_change'] for item in elo_history if item['elo_change'] < 0))

        # Calculate won and lost matches
        lifetime = player_stats.get('lifetime', {})
        won_matches = int(lifetime.get('Wins', 0))
        total_matches = int(lifetime.get('Matches', 0))
        lost_matches = total_matches - won_matches

        # Extract CS:GO legacy stats
        legacy_lifetime = legacy_stats.get('lifetime', {})
        csgo_wins = int(legacy_lifetime.get('Wins', 0))
        csgo_total = int(legacy_lifetime.get('Matches', 0))
        csgo_losses = csgo_total - csgo_wins
        csgo_kd = float(legacy_lifetime.get('Average K/D Ratio', 0))

        json_url = reverse('stats:player_json', kwargs={'nickname': faceit_data.get('nickname', nickname)})
        match_history_json_url = reverse('stats:player_match_history_json', kwargs={'nickname': faceit_data.get('nickname', nickname)})
        legacy_stats_json_url = reverse('stats:legacy_stats_json', kwargs={'nickname': faceit_data.get('nickname', nickname)})

        player_data = {
            'nickname': faceit_data.get('nickname', nickname),
            'avatar_url': faceit_data.get('avatar'),
            'steam_nickname': faceit_data.get('steam_nickname'),
            'country': faceit_data.get('country'),
            'faceit_url': faceit_url,
            'json_url': json_url,
            'match_history_json_url': match_history_json_url,
            'legacy_stats_json_url': legacy_stats_json_url,
            'current_elo': faceit_data.get('games', {}).get('cs2', {}).get('faceit_elo'),
            'level': skill_level,
            'level_badge_filename': get_level_badge_filename(skill_level),
            'won_elo': won_elo,
            'lost_elo': lost_elo,
            'won_matches': won_matches,
            'lost_matches': lost_matches,
            'csgo_wins': csgo_wins,
            'csgo_losses': csgo_losses,
            'csgo_kd': csgo_kd,
        }
    except RuntimeError as exc:
        error = str(exc)
        history = []
    except requests.RequestException as exc:
        error = f'Error fetching Faceit data: {exc}'
        history = []

    # Calculate wins and losses from current match history
    recent_wins = sum(1 for match in history if match.get('is_win') is True)
    recent_losses = sum(1 for match in history if match.get('is_win') is False)
    recent_matches_count = len([m for m in history if m.get('is_win') is not None])
    
    # Calculate win rate percentage
    win_rate = (recent_wins / recent_matches_count * 100) if recent_matches_count > 0 else 0

    return render(request, 'stats/player_profile.html', {
        'player': player_data,
        'history': history,
        'elo_history': elo_history,
        'verified': verified,
        'error': error,
        'json_url': json_url,
        'match_history_json_url': match_history_json_url,
        'recent_wins': recent_wins,
        'recent_losses': recent_losses,
        'recent_matches_count': recent_matches_count,
        'win_rate': round(win_rate, 1),
    })


def get_level_badge_filename(level):
    """Get level badge filename based on skill level"""
    if level is None:
        return '1.png'
    level = int(level)
    if level >= 10:
        return 'challenger.png'
    if level < 1:
        return '1.png'
    return f'{level}.png'


@require_http_methods(['GET'])
def player_json(request, nickname):
    try:
        faceit_data = fetch_faceit_data(nickname)
        return JsonResponse(faceit_data)
    except RuntimeError as exc:
        return JsonResponse({'error': str(exc)}, status=404)
    except requests.RequestException as exc:
        return JsonResponse({'error': f'Error fetching Faceit data: {exc}'}, status=500)


def player_match_history_json(request, nickname):
    try:
        faceit_data = fetch_faceit_data(nickname)
        player_id = faceit_data.get('player_id')
        if not player_id:
            return JsonResponse({'error': 'Player ID not found'}, status=404)
        match_history = fetch_match_history(player_id, limit=30)
        return JsonResponse(match_history)
    except RuntimeError as exc:
        return JsonResponse({'error': str(exc)}, status=404)
    except requests.RequestException as exc:
        return JsonResponse({'error': f'Error fetching match history: {exc}'}, status=500)


def legacy_stats_json(request, nickname):
    try:
        faceit_data = fetch_faceit_data(nickname)
        player_id = faceit_data.get('player_id')
        if not player_id:
            return JsonResponse({'error': 'Player ID not found'}, status=404)
        legacy_stats_data = fetch_legacy_stats(player_id)
        return JsonResponse(legacy_stats_data)
    except RuntimeError as exc:
        return JsonResponse({'error': str(exc)}, status=404)
    except requests.RequestException as exc:
        return JsonResponse({'error': f'Error fetching legacy stats: {exc}'}, status=500)


@require_http_methods(['GET'])
def match_details(request, match_id):
    """Display match stats"""
    try:
        match_data = fetch_match_stats(match_id)
        return JsonResponse(match_data)
    except RuntimeError as exc:
        return JsonResponse({'error': str(exc)}, status=404)
    except requests.RequestException as exc:
        return JsonResponse({'error': f'Error fetching match stats: {exc}'}, status=500)
