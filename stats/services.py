import os
import uuid

import requests
from django.conf import settings


FACEIT_API_URL = 'https://open.faceit.com/data/v4/players'


def fetch_faceit_data(nickname):
    api_key = settings.FACEIT_API_KEY or os.environ.get('FACEIT_API_KEY')
    if not api_key:
        raise RuntimeError('FACEIT_API_KEY is not configured in environment or settings.')

    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {api_key}',
    }

    try:
        uuid.UUID(nickname)
        response = requests.get(f'{FACEIT_API_URL}/{nickname}', headers=headers, timeout=10)
    except ValueError:
        response = requests.get(FACEIT_API_URL, headers=headers, params={'nickname': nickname}, timeout=10)

    try:
        response.raise_for_status()
    except requests.HTTPError as exc:
        if response.status_code == 404:
            raise RuntimeError(f'Player "{nickname}" was not found on Faceit.') from exc
        raise

    return response.json()


def fetch_match_history(player_id, limit=20):
    """Fetch player match history from Faceit API"""
    api_key = settings.FACEIT_API_KEY or os.environ.get('FACEIT_API_KEY')
    if not api_key:
        raise RuntimeError('FACEIT_API_KEY is not configured in environment or settings.')

    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {api_key}',
    }

    try:
        response = requests.get(
            f'https://open.faceit.com/data/v4/players/{player_id}/history',
            headers=headers,
            params={'game': 'cs2', 'limit': limit},
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f'Error fetching match history: {exc}')


def fetch_match_details(match_id):
    """Fetch match details from Faceit API"""
    api_key = settings.FACEIT_API_KEY or os.environ.get('FACEIT_API_KEY')
    if not api_key:
        raise RuntimeError('FACEIT_API_KEY is not configured in environment or settings.')

    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {api_key}',
    }

    try:
        response = requests.get(
            f'https://open.faceit.com/data/v4/matches/{match_id}',
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f'Error fetching match details: {exc}')


def fetch_match_stats(match_id):
    """Fetch match statistics from Faceit API"""
    api_key = settings.FACEIT_API_KEY or os.environ.get('FACEIT_API_KEY')
    if not api_key:
        raise RuntimeError('FACEIT_API_KEY is not configured in environment or settings.')

    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {api_key}',
    }

    try:
        response = requests.get(
            f'https://open.faceit.com/data/v4/matches/{match_id}/stats',
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f'Error fetching match stats: {exc}')


def fetch_elo_history(player_id, limit=30):
    """Fetch player ELO history stats from Faceit API"""
    api_key = settings.FACEIT_API_KEY or os.environ.get('FACEIT_API_KEY')
    if not api_key:
        raise RuntimeError('FACEIT_API_KEY is not configured in environment or settings.')

    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {api_key}',
    }

    try:
        response = requests.get(
            f'https://open.faceit.com/data/v4/players/{player_id}/history/stats/cs2',
            headers=headers,
            params={'limit': limit},
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f'Error fetching ELO history: {exc}')


def fetch_player_stats(player_id):
    """Fetch player lifetime stats from Faceit API"""
    api_key = settings.FACEIT_API_KEY or os.environ.get('FACEIT_API_KEY')
    if not api_key:
        raise RuntimeError('FACEIT_API_KEY is not configured in environment or settings.')

    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {api_key}',
    }

    try:
        response = requests.get(
            f'https://open.faceit.com/data/v4/players/{player_id}/games/cs2/stats',
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f'Error fetching player stats: {exc}')


def fetch_legacy_stats(player_id):
    """Fetch player legacy CS:GO (appId 730) stats from Faceit API"""
    api_key = settings.FACEIT_API_KEY or os.environ.get('FACEIT_API_KEY')
    if not api_key:
        raise RuntimeError('FACEIT_API_KEY is not configured in environment or settings.')

    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {api_key}',
    }

    try:
        response = requests.get(
            f'https://open.faceit.com/data/v4/players/{player_id}/games/cs2/stats',
            headers=headers,
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f'Error fetching legacy stats: {exc}')


def fetch_cs2_detailed_stats(player_id, limit=30):
    """Fetch detailed CS2 match statistics from Faceit API"""
    api_key = settings.FACEIT_API_KEY or os.environ.get('FACEIT_API_KEY')
    if not api_key:
        raise RuntimeError('FACEIT_API_KEY is not configured in environment or settings.')

    headers = {
        'Accept': 'application/json',
        'Authorization': f'Bearer {api_key}',
    }

    try:
        response = requests.get(
            f'https://open.faceit.com/data/v4/players/{player_id}/games/cs2/stats',
            headers=headers,
            params={'limit': limit},
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        raise RuntimeError(f'Error fetching CS2 detailed stats: {exc}')
