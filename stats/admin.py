from django.contrib import admin

from .models import EloHistory, Player


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ('nickname', 'country', 'current_elo', 'level')
    search_fields = ('nickname', 'steam_nickname', 'country')


@admin.register(EloHistory)
class EloHistoryAdmin(admin.ModelAdmin):
    list_display = ('player', 'elo', 'timestamp')
    list_filter = ('player',)
    ordering = ('-timestamp',)
