from django.db import models
from django.utils.html import format_html


class Player(models.Model):
    nickname = models.CharField(max_length=100, unique=True)
    avatar_url = models.URLField(blank=True, null=True)
    steam_nickname = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    faceit_url = models.URLField(blank=True, null=True)
    current_elo = models.IntegerField(blank=True, null=True)
    level = models.PositiveSmallIntegerField(blank=True, null=True)

    def __str__(self):
        return self.nickname

    def level_color(self):
        if self.level is None:
            return 'secondary'
        if self.level <= 2:
            return 'danger'
        if self.level <= 4:
            return 'warning'
        if self.level <= 6:
            return 'info'
        if self.level <= 8:
            return 'primary'
        return 'success'

    @property
    def elo_badge_filename(self):
        elo = self.current_elo or 0
        if elo >= 2001:
            return '10.png'
        if elo >= 1851:
            return '9.png'
        if elo >= 1701:
            return '8.png'
        if elo >= 1551:
            return '7.png'
        if elo >= 1401:
            return '6.png'
        if elo >= 1251:
            return '5.png'
        if elo >= 1101:
            return '4.png'
        if elo >= 951:
            return '3.png'
        if elo >= 801:
            return '2.png'
        return '1.png'

    @property
    def level_icon_svg(self):
        if self.level is None:
            return ''

        level = max(1, min(self.level, 10))
        colors = {
            1: '#d1d1d1',
            2: '#c0c0c0',
            3: '#ffa500',
            4: '#ff8c00',
            5: '#ff6f00',
            6: '#ffd700',
            7: '#00bfff',
            8: '#1e90ff',
            9: '#8a2be2',
            10: '#ff1493',
        }
        fill = colors.get(level, '#6c757d')

        return format_html(
            '<svg width="72" height="72" viewBox="0 0 72 72" xmlns="http://www.w3.org/2000/svg">'
            '<circle cx="36" cy="36" r="34" fill="{}" fill-opacity="0.14" stroke="{}" stroke-width="4" />'
            '<circle cx="36" cy="36" r="24" fill="{}" />'
            '<text x="50%" y="52%" dominant-baseline="middle" text-anchor="middle" font-family="Arial, sans-serif" font-size="28" fill="#ffffff" font-weight="700">{}</text>'
            '</svg>',
            fill,
            fill,
            fill,
            level,
        )


class EloHistory(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name='elo_history')
    elo = models.IntegerField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f'{self.player.nickname} — {self.elo} @ {self.timestamp:%Y-%m-%d %H:%M:%S}'
