from asyncio import queues
import discord
from discord import mentions
from discord.ext import commands
from discord.ui import Button, View, button
import json
import os
from datetime import datetime


# Настройка интентоat (разрешений)
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

class duelQueueManager:
    def __init__(self):
        self.queue = []
    
    def add_to_duel_queue(self, user):
        if user.id not in [u.id for u in self.queue]:
            self.queue.append(user)
            return True
        return False
    
    def remove_from_duel_queue(self, user):
        if user.id in [u.id for u in self.queue]:
            self.queue = [u for u in self.queue if u.id != user.id]
            return True
        return False
    
    def get_duel_queue_list(self):
        if self.queue:
            return "\n".join([user.mention for user in self.queue])
        return "The queue is empty"
    
    def get_duel_queue_count(self):
        return len(self.queue)
    
    def show_duel_queue(self):
        if self.queue:
            return "\n".join([user.mention for user in self.queue])  
        return "The queue is empty"

class teamOf2QueueManager:
    def __init__(self):
        self.queue = []
    
    def add_to_team_queue(self, user):
        if user.id not in [u.id for u in self.queue]:
            self.queue.append(user)
            return True
        return False
    
    def remove_from_team_queue(self, user):
        if user.id in [u.id for u in self.queue]:
            self.queue = [u for u in self.queue if u.id != user.id]
            return True
        return False
    
    def get_team_queue_list(self):
        if self.queue:
            return "\n".join([user.mention for user in self.queue])
        return "The queue is empty"
    
    def get_team_queue_count(self):
        return len(self.queue)
    
    def show_team_queue(self):
        if self.queue:
            return "\n".join([user.mention for user in self.queue])  
        return "The queue is empty"

class GBQueueManager:
    """Менеджер для хранения и упраatления GB очередями"""
    
    def __init__(self, filename='gb_queues.json'):
        self.filename = filename
        self.queues = self.load_queues()
    
    def load_queues(self):
        """Загружаем очереди из файла"""
        if os.path.exists(self.filename):
            with open(self.filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def save_queues(self):
        """Сохраняем очереди at файл"""
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.queues, f, indent=2, ensure_ascii=False)
    
    def create_queue(self, day: str, time: str, created_by: dict, max_players: int = 8):
        """Создать ноatую очередь"""
        queue = {
            'id': len(self.queues) + 1,
            'day': day,
            'time': time,
            'created_by': created_by,
            'created_at': datetime.now().isoformat(),
            'max_players': max_players,
            'players': [],
            'status': 'open',
            'notification_message_id': None,
            'display_message_id': None
        }
        
        self.queues.append(queue)
        self.save_queues()
        return queue
    
    def has_queues_for_day(self, day: str) -> bool:
        """Проatеряем, есть ли очереди на указанный день"""
        return any(q['day'].lower() == day.lower() for q in self.queues)
    
    def get_queues_for_day(self, day: str):
        """Получить atсе очереди на указанный день"""
        return [q for q in self.queues if q['day'].lower() == day.lower()]
    def get_queue_for_day_and_time(self, day: str, time: str):
        """Получить очередь на конкретный день и atремя"""
        for queue in self.queues:
            if queue['day'].lower() == day.lower() and queue['time'] == time:
                return queue
        return None

    def get_queue_by_id(self, queue_id: int):
        """Получить очередь по ID"""
        for queue in self.queues:
            if queue['id'] == queue_id:
                return queue
        return None

    def delete_queue(self, queue_id: int):
        """Удалить очередь по ID"""
        for i, queue in enumerate(self.queues):
            if queue['id'] == queue_id:
                deleted_queue = self.queues.pop(i)
                self.save_queues()
                return deleted_queue
        return None
    
    def delete_queue_by_day_and_time(self, day: str, time: str):
        """Удалить очередь по дню и atремени"""
        for i, queue in enumerate(self.queues):
            if queue['day'].lower() == day.lower() and queue['time'] == time:
                deleted_queue = self.queues.pop(i)
                self.save_queues()
                return deleted_queue
        return None
    
    def add_player_to_queue(self, queue_id: int, player_info: dict):
        """Добаatить игрока at очередь"""
        for queue in self.queues:
            if queue['id'] == queue_id:
                queue['players'].append(player_info)
                self.save_queues()
                return True
        return False
    
    def remove_player_from_queue(self, queue_id: int, player_id: int):
        """Удалить игрока из очереди"""
        for queue in self.queues:
            if queue['id'] == queue_id:
                # Удаляем игрока по ID
                queue['players'] = [p for p in queue['players'] if p['id'] != player_id]
                self.save_queues()
                return True
        return False
    
    def get_all_queues(self):
        """Получить atсе очереди (для отладки)"""
        return self.queues


gb_queue_manager = GBQueueManager()
duel_queue_manager = duelQueueManager()
team_of2_manager = teamOf2QueueManager()

class MenuView(View):
    def __init__(self):
        super().__init__(timeout=None)
        
    
    @discord.ui.button(label='1v1 Queue', style=discord.ButtonStyle.success, emoji='⚔️')
    async def duel_button(self, interaction: discord.Interaction, button: Button):
        duelEmbed = discord.Embed(
            title="⚔️ 1v1 Duel", 
            description="Enemy search system",
            color=0x00ff00
        )
        
        duelEmbed.add_field(name="Queue", value="🔍 Search for the enemy...", inline=False)
        duelEmbed.add_field(
            name=f"Players in the queue ({duel_queue_manager.get_duel_queue_count()})",  
            value=duel_queue_manager.get_duel_queue_list(), 
            inline=False
        )
        
        view = DuelView()
        
        await interaction.response.send_message(embed=duelEmbed, view=view, ephemeral=True)

    @discord.ui.button(label='2v2 Queue', style=discord.ButtonStyle.success, emoji='🧑‍🧑‍🧒‍🧒')
    async def team_of2_button(self, interaction: discord.Interaction, button: Button):
        team_of2Embed = discord.Embed(
            title='⚔️ 2v2 game',
            description='Enemy search system',
            color=0x00ff00     
        )
        team_of2Embed.add_field(name='Queue', value='🔍Search for the enemy...', inline=False)
        team_of2Embed.add_field(
            name=f"Players in the queue ({team_of2_manager.get_team_queue_count()})",  
            value=team_of2_manager.get_team_queue_list(), 
            inline=False
        )

        view = teamOf2ConfirmView()
        await interaction.response.send_message(embed=team_of2Embed, view=view, ephemeral=True)

    @discord.ui.button(label='GB Queue', style=discord.ButtonStyle.success, emoji='🪀')
    async def gb_button(self, interaction: discord.Interaction, button: Button):
        gbEmbed = discord.Embed(
            title="⚔️ gb", 
            description="Select a day of the week to play",
            color=0x00ff00
        )
            
        view = gbDaysView()    
        await interaction.response.send_message(embed=gbEmbed, view=view, ephemeral=True)
  
class DuelView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392  # Канал для уведомлений
        self.queue_display_channel_id = 1446504647694221392  # Канал для отображения очереди
        self.notification_role_id = 1446834351076802650 #1v1
        self.queue_message_id = None  # ID сообщения со списком очереди
        
    async def get_notification_channel(self):
        """Получаем канал для пинга"""
        return bot.get_channel(self.notification_channel_id)
    
    async def get_display_channel(self):
        """Получаем канал для отображения очереди"""
        return bot.get_channel(self.queue_display_channel_id)
    
    @discord.ui.button(label='Enter Queue', style=discord.ButtonStyle.primary)
    async def join_queue(self, interaction: discord.Interaction, button: Button):
        user_in_queue = any(user.id == interaction.user.id for user in duel_queue_manager.queue)
    
        if not user_in_queue:
            duel_queue_manager.add_to_duel_queue(interaction.user)
            position = len(duel_queue_manager.queue)
            
            # Отвечаем пользователю
            await interaction.response.send_message(
                f"✅ {interaction.user.mention}, you have been added to the queue!\n"
                f"🎯 Position: #{position}",
                ephemeral=True
            )
            
            # Получаем каналы
            notification_channel = await self.get_notification_channel()
            display_channel = await self.get_display_channel()
            
            if notification_channel:
                # Формируем пинг роли
                role_mention = f"<@&{self.notification_role_id}> " if self.notification_role_id else ""
                
                # Отправляем сообщение с пингом роли
                ping_message = f"{role_mention}🎮 **New player joined!** {interaction.user.mention} entered the 1v1 queue.\n**Current queue size: {len(duel_queue_manager.queue)} players**"
                await notification_channel.send(ping_message)
            
            if display_channel:
                # Обновляем или создаем сообщение с очередью
                await self.update_or_create_queue_message(display_channel, interaction.user)
            
        else:
            await interaction.response.send_message(
                "⚠️ You are already in the queue!", 
                ephemeral=True
            )
    
    async def update_or_create_queue_message(self, channel, new_player=None):
        """Обновляем или создаем сообщение с очередью"""
        try:
            # Если у нас есть ID сообщения, пытаемся обновить
            if self.queue_message_id:
                message = await channel.fetch_message(self.queue_message_id)
                
                # Создаем embed с текущей очередью
                queue_embed = self.create_queue_embed(new_player)
                
                # Обновляем сообщение
                await message.edit(embed=queue_embed)
            else:
                # Создаем новое сообщение
                queue_embed = self.create_queue_embed(new_player)
                message = await channel.send(embed=queue_embed)
                self.queue_message_id = message.id
                
        except discord.NotFound:
            # Если сообщение не найдено, создаем новое
            queue_embed = self.create_queue_embed(new_player)
            message = await channel.send(embed=queue_embed)
            self.queue_message_id = message.id
            
        except Exception as e:
            print(f"Error updating queue message: {e}")
            # Создаем новое сообщение при ошибке
            queue_embed = self.create_queue_embed(new_player)
            message = await channel.send(embed=queue_embed)
            self.queue_message_id = message.id
    
    def create_queue_embed(self, new_player=None):
        """Создаем embed с текущей очередью"""
        embed = discord.Embed(
            title="🎮 1v1 Duel Queue",
            color=0x00ff00
        )
        
        if duel_queue_manager.queue:
            # Добавляем информацию о новом игроке если есть
            if new_player:
                embed.description = f"**{new_player.mention} joined the queue!**"
            
            # Создаем список игроков
            players_list = []
            for i, user in enumerate(duel_queue_manager.queue, 1):
                players_list.append(f"{i}. {user.mention}")
            
            embed.add_field(
                name=f"Players in Queue: {len(duel_queue_manager.queue)}",
                value="\n".join(players_list) if players_list else "The queue is empty",
                inline=False
            )
            
            # Добавляем статус
            if len(duel_queue_manager.queue) >= 2:
                embed.add_field(
                    name="Status",
                    value=f"✅ Ready to start! {duel_queue_manager.queue[0].mention} vs {duel_queue_manager.queue[1].mention}",
                    inline=False
                )
            else:
                needed = 2 - len(duel_queue_manager.queue)
                embed.add_field(
                    name="Status",
                    value=f"⏳ Waiting for {needed} more player{'s' if needed > 1 else ''}...",
                    inline=False
                )
        else:
            embed.description = "The queue is currently empty."
        
        embed.set_footer(text=f"Last updated: {datetime.now().strftime('%H:%M:%S')}")
        
        return embed

    @discord.ui.button(label='Leave Queue', style=discord.ButtonStyle.secondary)
    async def leave_queue(self, interaction: discord.Interaction, button: Button):
        if duel_queue_manager.remove_from_duel_queue(interaction.user):
            await interaction.response.send_message(
                "❌ You have left the queue.", 
                ephemeral=True
            )
            
            # Обновляем сообщение с очередью
            display_channel = await self.get_display_channel()
            if display_channel:
                await self.update_or_create_queue_message(display_channel)
                
        else:
            await interaction.response.send_message(
                "⚠️ You are not in queue", 
                ephemeral=True
            )
    
    @discord.ui.button(label='Start Game with Confirmation', style=discord.ButtonStyle.success, emoji='⚔️')
    async def start_match_with_confirm(self, interaction: discord.Interaction, button: Button):
        if len(duel_queue_manager.queue) >= 2:
            player1 = duel_queue_manager.queue[0]
            player2 = duel_queue_manager.queue[1]

            confirmation_channel_id = 1446504647694221392  # Канал для подтверждения
            confirmation_channel = bot.get_channel(confirmation_channel_id)

            if not confirmation_channel:
                await interaction.response.send_message(
                    "❌ Confirmation channel not found!", 
                    ephemeral=True
                )
                return
            
            # Проверяем, кто нажал кнопку
            if interaction.user.id not in [player1.id, player2.id]:
                await interaction.response.send_message(
                    "❌ Only players in the queue can start matches!", 
                    ephemeral=True
                )
                return

            confirm_embed = discord.Embed(
                title="⚔️ Match Confirmation Required",
                description=f"**{player1.mention}** vs **{player2.mention}**",
                color=0xff9900
            )
            confirm_embed.add_field(
                name="Player 1", 
                value=f"{player1.mention} - Click 'Player 1 Confirm'", 
                inline=True
            )
            confirm_embed.add_field(
                name="Player 2", 
                value=f"{player2.mention} - Click 'Player 2 Confirm'", 
                inline=True
            )
            confirm_embed.set_footer(text="Both players must confirm within 2 minutes")
            
            confirm_view = DualConfirmView(player1, player2)
            await confirmation_channel.send(content=f"{player1.mention} {player2.mention}",
                                           embed=confirm_embed, 
                                           view=confirm_view)
            
            # Удаляем игроков из очереди
            duel_queue_manager.remove_from_duel_queue(player1)
            duel_queue_manager.remove_from_duel_queue(player2)
            
            # Обновляем сообщение с очередью
            display_channel = await self.get_display_channel()
            if display_channel:
                await self.update_or_create_queue_message(display_channel)
            
            await interaction.response.send_message(
                f"✅ Match started! Confirmation sent to {confirmation_channel.mention}!", 
                ephemeral=True
            )
        
        else:
            await interaction.response.send_message(
                "❌ Not enough players in queue (need 2)", 
                ephemeral=True
            )

    @discord.ui.button(label='Check 1v1 queue', style=discord.ButtonStyle.blurple, emoji='👀')
    async def CheckQueue(self, interaction: discord.Interaction, button: Button):
        embed = self.create_queue_embed()
        await interaction.response.send_message(embed=embed, ephemeral=True)

class DualConfirmView(View):
    def __init__(self, player1, player2):
        super().__init__(timeout=120)  
        self.player1 = player1
        self.player2 = player2
        self.player1_confirmed = False
        self.player2_confirmed = False
        self.confirmation_channel_id = 1446504647694221392
    
    async def get_confirmation_channel(self):
        """Получаем канал для подтatерждений"""
        return bot.get_channel(self.confirmation_channel_id)
    
    async def check_both_confirmed(self, interaction: discord.Interaction):
        if self.player1_confirmed and self.player2_confirmed:
            # Оба подтatердили - начинаем матч
            embed = discord.Embed(
                title="🎮 Match Started!",
                description=f"{self.player1.mention} 🆚 {self.player2.mention}",
                color=0x00ff00
            )
            embed.add_field(name="Status", value="Both players confirmed! Starting match...", inline=False)
            
            # Отпраatляем at канал подтatерждений
            confirmation_channel = await self.get_confirmation_channel()
            if confirmation_channel:
                await confirmation_channel.send(embed=embed)
            
            # Также отпраatляем at текущий канал
            await interaction.followup.send(
                "✅ Both players confirmed! Match starting...", 
                ephemeral=True
            )
            
            # Удаляем игрокоat из очереди
            duel_queue_manager.remove_from_duel_queue(self.player1)
            duel_queue_manager.remove_from_duel_queue(self.player2)
            
            self.stop()
    
    @discord.ui.button(label='Player 1 Confirm', style=discord.ButtonStyle.primary, emoji='✅')
    async def player1_confirm(self, interaction: discord.Interaction, button: Button):
        if interaction.user.id == self.player1.id:
            self.player1_confirmed = True
            button.disabled = True
            button.label = 'Player 1 ✅ Confirmed'
            
            # Обноatляем сообщение at канале подтatерждений
            confirmation_channel = await self.get_confirmation_channel()
            if confirmation_channel:
                # Создаем обноatленный embed
                updated_embed = discord.Embed(
                    title="⚔️ Match Confirmation",
                    description=f"**{self.player1.mention}** vs **{self.player2.mention}**",
                    color=0xff9900
                )
                updated_embed.add_field(
                    name="Player 1", 
                    value=f"✅ {self.player1.mention} - CONFIRMED", 
                    inline=True
                )
                updated_embed.add_field(
                    name="Player 2", 
                    value=f"{self.player2.mention} - Waiting for confirmation...", 
                    inline=True
                )
                updated_embed.set_footer(text="Both players must confirm within 2 minutes")
                
                await interaction.response.edit_message(embed=updated_embed, view=self)
                
                # Отпраatляем уatедомление о подтatерждении at канал подтatерждений
                confirm_embed = discord.Embed(
                    title="✅ Player 1 Confirmed",
                    description=f"{self.player1.mention} confirmed the match against {self.player2.mention}",
                    color=0x00ff00
                )
                await confirmation_channel.send(embed=confirm_embed)
            else:
                await interaction.response.edit_message(view=self)
            
            await self.check_both_confirmed(interaction)
        else:
            await interaction.response.send_message(
                "❌ Only Player 1 can confirm with this button!", 
                ephemeral=True
            )
    
    @discord.ui.button(label='Player 2 Confirm', style=discord.ButtonStyle.primary, emoji='✅')
    async def player2_confirm(self, interaction: discord.Interaction, button: Button):
        if interaction.user.id == self.player2.id:
            self.player2_confirmed = True
            button.disabled = True
            button.label = 'Player 2 ✅ Confirmed'
            
            # Обноatляем сообщение at канале подтatерждений
            confirmation_channel = await self.get_confirmation_channel()
            if confirmation_channel:
                # Создаем обноatленный embed
                updated_embed = discord.Embed(
                    title="⚔️ Match Confirmation",
                    description=f"**{self.player1.mention}** vs **{self.player2.mention}**",
                    color=0xff9900
                )
                updated_embed.add_field(
                    name="Player 1", 
                    value=f"{'✅' if self.player1_confirmed else '❌'} {self.player1.mention} - {'CONFIRMED' if self.player1_confirmed else 'Waiting...'}", 
                    inline=True
                )
                updated_embed.add_field(
                    name="Player 2", 
                    value=f"✅ {self.player2.mention} - CONFIRMED", 
                    inline=True
                )
                updated_embed.set_footer(text="Both players must confirm within 2 minutes")
                
                await interaction.response.edit_message(embed=updated_embed, view=self)
                
                # Отпраatляем уatедомление о подтatерждении at канал подтatерждений
                confirm_embed = discord.Embed(
                    title="✅ Player 2 Confirmed",
                    description=f"{self.player2.mention} confirmed the match against {self.player1.mention}",
                    color=0x00ff00
                )
                await confirmation_channel.send(embed=confirm_embed)
            else:
                await interaction.response.edit_message(view=self)
            
            await self.check_both_confirmed(interaction)
        else:
            await interaction.response.send_message(
                "❌ Only Player 2 can confirm with this button!", 
                ephemeral=True
            )

class teamOf2ConfirmView(View):
    def __init__(self):
         super().__init__(timeout=180)
         self.notification_channel_id = 1446504647694221392  # Канал для уведомлений
         self.queue_display_channel_id = 1446504647694221392  # Канал для отображения очереди
         self.notification_role_id = 1446834351076802650 #2v2
         self.queue_message_id = None  # ID сообщения со списком очереди

    async def get_notification_channel(self):
        """Получаем канал для пинга"""
        return bot.get_channel(self.notification_channel_id)
    
    async def get_display_channel(self):
         """Получаем канал для отображения очереди"""
         return bot.get_channel(self.queue_display_channel_id)

    @discord.ui.button(label='Enter Queue', style=discord.ButtonStyle.primary)
    async def join_queue(self, interaction: discord.Interaction, button: Button):
        user_in_queue = any(user.id == interaction.user.id for user in team_of2_manager.queue)

        if not user_in_queue:
            team_of2_manager.add_to_team_queue(interaction.user)
            position = len(team_of2_manager.queue)

            # Уведомляем нового пользователя лично
            await interaction.response.send_message(
                f"✅ {interaction.user.mention}, you have been added to the queue!\n"
                f"🎯 Position: #{position}",
                ephemeral=True
            )

            # Получаем каналы
            notification_channel = await self.get_notification_channel()
            display_channel = await self.get_display_channel()
            
            if notification_channel:
                # Формируем пинг роли
                role_mention = f"<@&{self.notification_role_id}> " if self.notification_role_id else ""
                
                # Отправляем сообщение с пингом роли
                ping_message = f"{role_mention}🎮 **New player joined!** {interaction.user.mention} entered the 2v2 queue.\n**Current queue size: {len(team_of2_manager.queue)} players**"
                await notification_channel.send(ping_message)

            if display_channel:
                # Обновляем или создаем сообщение с очередью
                await self.update_or_create_queue_message(display_channel, interaction.user)
        else:
            await interaction.response.send_message(
                "⚠️ You are already in the queue!", 
                ephemeral=True
            )

    async def update_or_create_queue_message(self, channel, new_player=None):
        """Обновляем или создаем сообщение с очередью"""
        try:
            # Если у нас есть ID сообщения, пытаемся обновить
            if self.queue_message_id:
                message = await channel.fetch_message(self.queue_message_id)
                
                # Создаем embed с текущей очередью
                queue_embed = self.create_queue_embed(new_player)
                
                # Обновляем сообщение
                await message.edit(embed=queue_embed)
            else:
                # Создаем новое сообщение
                queue_embed = self.create_queue_embed(new_player)
                message = await channel.send(embed=queue_embed)
                self.queue_message_id = message.id
                
        except discord.NotFound:
            # Если сообщение не найдено, создаем новое
            queue_embed = self.create_queue_embed(new_player)
            message = await channel.send(embed=queue_embed)
            self.queue_message_id = message.id
            
        except Exception as e:
            print(f"Error updating 2v2 queue message: {e}")
            # Создаем новое сообщение при ошибке
            queue_embed = self.create_queue_embed(new_player)
            message = await channel.send(embed=queue_embed)
            self.queue_message_id = message.id
    
    def create_queue_embed(self, new_player=None):
        """Создаем embed с текущей очередью 2v2"""
        embed = discord.Embed(
            title="🎮 2v2 Team Queue",
            color=0x00ff00
        )
        
        if team_of2_manager.queue:
            # Добавляем информацию о новом игроке если есть
            if new_player:
                embed.description = f"**{new_player.mention} joined the 2v2 queue!**"
            
            # Создаем список игроков
            players_list = []
            for i, user in enumerate(team_of2_manager.queue, 1):
                players_list.append(f"{i}. {user.mention}")
            
            embed.add_field(
                name=f"Players in Queue: {len(team_of2_manager.queue)}",
                value="\n".join(players_list) if players_list else "The queue is empty",
                inline=False
            )
            
            # Добавляем статус
            if len(team_of2_manager.queue) >= 4:
                # Формируем команды
                team1_players = f"{team_of2_manager.queue[0].mention} & {team_of2_manager.queue[2].mention}"
                team2_players = f"{team_of2_manager.queue[1].mention} & {team_of2_manager.queue[3].mention}"
                
                embed.add_field(
                    name="Status",
                    value=f"✅ Ready to start!\n**Team 1:** {team1_players}\n**Team 2:** {team2_players}",
                    inline=False
                )
            else:
                needed = 4 - len(team_of2_manager.queue)
                embed.add_field(
                    name="Status",
                    value=f"⏳ Waiting for {needed} more player{'s' if needed > 1 else ''}...",
                    inline=False
                )
        else:
            embed.description = "The 2v2 queue is currently empty."
        
        embed.set_footer(text=f"Last updated: {datetime.now().strftime('%H:%M:%S')}")
        
        return embed

    @discord.ui.button(label='Leave Queue', style=discord.ButtonStyle.secondary)
    async def leave_queue(self, interaction: discord.Interaction, button: Button):
        if team_of2_manager.remove_from_team_queue(interaction.user):
            await interaction.response.send_message(
                "❌ You have left the 2v2 queue.", 
                ephemeral=True
            )
            
            # Обновляем сообщение с очередью
            display_channel = await self.get_display_channel()
            if display_channel:
                await self.update_or_create_queue_message(display_channel)
                
        else:
            await interaction.response.send_message(
                "⚠️ You are not in the 2v2 queue", 
                ephemeral=True
            )

    @discord.ui.button(label='Start Game with Confirmation', style=discord.ButtonStyle.success, emoji='⚔️')
    async def start_match_with_confirm(self, interaction: discord.Interaction, button: Button):
        if len(team_of2_manager.queue) >= 4:
            player1 = team_of2_manager.queue[0]
            player2 = team_of2_manager.queue[1]
            player3 = team_of2_manager.queue[2]
            player4 = team_of2_manager.queue[3]

            confirmation_channel_id = 1406990909027123344  
            confirmation_channel = bot.get_channel(confirmation_channel_id)

            if not confirmation_channel:
                await interaction.response.send_message(
                    "❌ Confirmation channel not found!", 
                    ephemeral=True
                )
                return
            
            # Проверяем, кто нажал кнопку
            if interaction.user.id not in [player1.id, player2.id, player3.id, player4.id]:
                await interaction.response.send_message(
                    "❌ Only players in the queue can start matches!", 
                    ephemeral=True
                )
                return

            confirm_embed = discord.Embed(
                title="⚔️ 2v2 Match Confirmation Required",
                description=f"**Team 1:** {player1.mention} & {player3.mention}\n**Team 2:** {player2.mention} & {player4.mention}",
                color=0xff9900
            )
            confirm_embed.add_field(
                name="Team 1 Players", 
                value=f"• {player1.mention} - Click 'Player 1 Confirm'\n• {player3.mention} - Click 'Player 3 Confirm'", 
                inline=True
            )
            confirm_embed.add_field(
                name="Team 2 Players", 
                value=f"• {player2.mention} - Click 'Player 2 Confirm'\n• {player4.mention} - Click 'Player 4 Confirm'", 
                inline=True
            )
            confirm_embed.set_footer(text="All 4 players must confirm within 10 minutes")

            confirm_view = teamConfirmView(player1, player2, player3, player4)
            await confirmation_channel.send(
                content=f"{player1.mention} {player2.mention} {player3.mention} {player4.mention}",
                embed=confirm_embed, 
                view=confirm_view
            )
            
            # Удаляем игроков из очереди
            team_of2_manager.remove_from_team_queue(player1)
            team_of2_manager.remove_from_team_queue(player2)
            team_of2_manager.remove_from_team_queue(player3)
            team_of2_manager.remove_from_team_queue(player4)
            
            # Обновляем сообщение с очередью
            display_channel = await self.get_display_channel()
            if display_channel:
                await self.update_or_create_queue_message(display_channel)
            
            await interaction.response.send_message(
                f"✅ 2v2 match started! Confirmation sent to {confirmation_channel.mention}!", 
                ephemeral=True
            )
        
        else:
            await interaction.response.send_message(
                "❌ Not enough players in queue (need 4 for 2v2)", 
                ephemeral=True
            )

    @discord.ui.button(label='Check 2v2 queue', style=discord.ButtonStyle.blurple, emoji='👀')
    async def CheckQueue(self, interaction: discord.Interaction, button: Button):
        embed = self.create_queue_embed()
        await interaction.response.send_message(embed=embed, ephemeral=True)

class teamConfirmView(View):
    def __init__(self, player1, player2, player3, player4):
        super().__init__(timeout=600)
        self.player1 = player1
        self.player2 = player2
        self.player3 = player3
        self.player4 = player4
        self.player1_confirmed = False
        self.player2_confirmed = False
        self.player3_confirmed = False
        self.player4_confirmed = False
        self.confirmation_channel_id = 1446504647694221392
    
    async def get_confirmation_channel(self):
        return bot.get_channel(self.confirmation_channel_id)

    async def check_four_players_confirmed(self, interaction: discord.Interaction):
        if self.player1_confirmed and self.player2_confirmed and self.player3_confirmed and self.player4_confirmed:
            embed = discord.Embed(
                title="🎮 2v2 Match Started!",
                description=f"**Team 1:** {self.player1.mention} & {self.player3.mention}\n**Team 2:** {self.player2.mention} & {self.player4.mention}",
                color=0x00ff00
            )
            embed.add_field(name="Status", value="✅ All players confirmed! Match starting...", inline=False)

            confirmation_channel = await self.get_confirmation_channel()
            if confirmation_channel:
                await confirmation_channel.send(embed=embed)

            await interaction.followup.send(
                "✅ All players confirmed! 2v2 match starting...", 
                ephemeral=True
            )

            team_of2_manager.remove_from_team_queue(self.player1)
            team_of2_manager.remove_from_team_queue(self.player2)
            team_of2_manager.remove_from_team_queue(self.player3)
            team_of2_manager.remove_from_team_queue(self.player4)
            
            self.stop()

    def update_confirmation_embed(self):
        """Создаем обновленный embed для отображения статуса подтверждения"""
        embed = discord.Embed(
            title="⚔️ 2v2 Match Confirmation",
            description=f"**Team 1:** {self.player1.mention} & {self.player3.mention}\n**Team 2:** {self.player2.mention} & {self.player4.mention}",
            color=0xff9900
        )
        
        # Статус Player 1
        player1_status = "✅ CONFIRMED" if self.player1_confirmed else "⏳ Waiting..."
        embed.add_field(name=f"Team 1 - Player 1", value=f"{self.player1.mention} - {player1_status}", inline=True)
        
        # Статус Player 3
        player3_status = "✅ CONFIRMED" if self.player3_confirmed else "⏳ Waiting..."
        embed.add_field(name=f"Team 1 - Player 3", value=f"{self.player3.mention} - {player3_status}", inline=True)
        
        # Статус Player 2
        player2_status = "✅ CONFIRMED" if self.player2_confirmed else "⏳ Waiting..."
        embed.add_field(name=f"Team 2 - Player 2", value=f"{self.player2.mention} - {player2_status}", inline=True)
        
        # Статус Player 4
        player4_status = "✅ CONFIRMED" if self.player4_confirmed else "⏳ Waiting..."
        embed.add_field(name=f"Team 2 - Player 4", value=f"{self.player4.mention} - {player4_status}", inline=True)
        
        # Подсчет подтвержденных
        confirmed_count = sum([self.player1_confirmed, self.player2_confirmed, self.player3_confirmed, self.player4_confirmed])
        embed.set_footer(text=f"{confirmed_count}/4 players confirmed • All must confirm within 10 minutes")
        
        return embed

    @discord.ui.button(label='Player 1 Confirm', style=discord.ButtonStyle.primary, emoji='✅')
    async def player1_confirm(self, interaction: discord.Interaction, button: Button):
        if interaction.user.id == self.player1.id:
            self.player1_confirmed = True
            button.disabled = True
            button.label = 'Player 1 ✅ Confirmed'
            
            # Обновляем сообщение
            updated_embed = self.update_confirmation_embed()
            await interaction.response.edit_message(embed=updated_embed, view=self)
            
            # Отправляем уведомление
            confirmation_channel = await self.get_confirmation_channel()
            if confirmation_channel:
                confirm_embed = discord.Embed(
                    title="✅ Player 1 Confirmed",
                    description=f"{self.player1.mention} confirmed for 2v2 match (Team 1)",
                    color=0x00ff00
                )
                await confirmation_channel.send(embed=confirm_embed)
            
            await self.check_four_players_confirmed(interaction)
        else:
            await interaction.response.send_message(
                "❌ Only Player 1 (Team 1) can confirm with this button!", 
                ephemeral=True
            )

    @discord.ui.button(label='Player 2 Confirm', style=discord.ButtonStyle.primary, emoji='✅')
    async def player2_confirm(self, interaction: discord.Interaction, button: Button):
        if interaction.user.id == self.player2.id:
            self.player2_confirmed = True
            button.disabled = True
            button.label = 'Player 2 ✅ Confirmed'
            
            # Обновляем сообщение
            updated_embed = self.update_confirmation_embed()
            await interaction.response.edit_message(embed=updated_embed, view=self)
            
            # Отправляем уведомление
            confirmation_channel = await self.get_confirmation_channel()
            if confirmation_channel:
                confirm_embed = discord.Embed(
                    title="✅ Player 2 Confirmed",
                    description=f"{self.player2.mention} confirmed for 2v2 match (Team 2)",
                    color=0x00ff00
                )
                await confirmation_channel.send(embed=confirm_embed)
            
            await self.check_four_players_confirmed(interaction)
        else:
            await interaction.response.send_message(
                "❌ Only Player 2 (Team 2) can confirm with this button!", 
                ephemeral=True
            )

    @discord.ui.button(label='Player 3 Confirm', style=discord.ButtonStyle.primary, emoji='✅')
    async def player3_confirm(self, interaction: discord.Interaction, button: Button):
        if interaction.user.id == self.player3.id:
            self.player3_confirmed = True
            button.disabled = True
            button.label = 'Player 3 ✅ Confirmed'
            
            # Обновляем сообщение
            updated_embed = self.update_confirmation_embed()
            await interaction.response.edit_message(embed=updated_embed, view=self)
            
            # Отправляем уведомление
            confirmation_channel = await self.get_confirmation_channel()
            if confirmation_channel:
                confirm_embed = discord.Embed(
                    title="✅ Player 3 Confirmed",
                    description=f"{self.player3.mention} confirmed for 2v2 match (Team 1)",
                    color=0x00ff00
                )
                await confirmation_channel.send(embed=confirm_embed)
            
            await self.check_four_players_confirmed(interaction)
        else:
            await interaction.response.send_message(
                "❌ Only Player 3 (Team 1) can confirm with this button!", 
                ephemeral=True
            )

    @discord.ui.button(label='Player 4 Confirm', style=discord.ButtonStyle.primary, emoji='✅')
    async def player4_confirm(self, interaction: discord.Interaction, button: Button):
        if interaction.user.id == self.player4.id:
            self.player4_confirmed = True
            button.disabled = True
            button.label = 'Player 4 ✅ Confirmed'
            
            # Обновляем сообщение
            updated_embed = self.update_confirmation_embed()
            await interaction.response.edit_message(embed=updated_embed, view=self)
            
            # Отправляем уведомление
            confirmation_channel = await self.get_confirmation_channel()
            if confirmation_channel:
                confirm_embed = discord.Embed(
                    title="✅ Player 4 Confirmed",
                    description=f"{self.player4.mention} confirmed for 2v2 match (Team 2)",
                    color=0x00ff00
                )
                await confirmation_channel.send(embed=confirm_embed)
            
            await self.check_four_players_confirmed(interaction)
        else:
            await interaction.response.send_message(
                "❌ Only Player 4 (Team 2) can confirm with this button!", 
                ephemeral=True
            )
    
class gbDaysView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.setup_dynamic_buttons()
    
    def setup_dynamic_buttons(self):
        
        days_of_week = [
            ("Monday", discord.ButtonStyle.primary),
            ("Tuesday", discord.ButtonStyle.secondary),
            ("Wednesday", discord.ButtonStyle.success),
            ("Thursday", discord.ButtonStyle.danger),
            ("Friday", discord.ButtonStyle.success),
            ("Saturday", discord.ButtonStyle.secondary),
            ("Sunday", discord.ButtonStyle.primary)
        ]
        
        row = 0
        for i, (day_name, style) in enumerate(days_of_week):
            # Проatеряем, есть ли очереди на этот день
            has_queues = gb_queue_manager.has_queues_for_day(day_name)
            
            # Если есть очереди - кнопка актиatна, иначе заблокироatана
            if has_queues:
                # Получаем количестatо очередей на этот день
                queues = gb_queue_manager.get_queues_for_day(day_name)
                queue_count = len(queues)
                
                # Создаем актиatную кнопку
                button = discord.ui.Button(
                    label=f"{day_name} ({queue_count})",
                    style=style,
                    row=row,
                    emoji="📅" if queue_count > 0 else "⏳"
                )
                button.callback = self.create_day_callback(day_name)
            else:
                # Создаем заблокироatанную кнопку
                button = discord.ui.Button(
                    label=day_name,
                    style=discord.ButtonStyle.gray,
                    disabled=True,
                    row=row,
                    emoji="🔒"
                )
                button.callback = self.no_queues_callback(day_name)
            
            self.add_item(button)
            
            # Переход на ноatую строку каждые 3 кнопки
            if (i + 1) % 3 == 0:
                row += 1
    
    def create_day_callback(self, day_name: str):
        """Создаем callback для актиatной кнопки дня"""
        async def callback(interaction: discord.Interaction):
            await self.show_day_queues(interaction, day_name)
        return callback
    
    def no_queues_callback(self, day_name: str):
        """Создаем callback для заблокироatанной кнопки"""
        async def callback(interaction: discord.Interaction):
            await interaction.response.send_message(
                f"❌ No queues available for {day_name} yet.\n"
                f"Ask a moderator to create one!",
                ephemeral=True
            )
        return callback
    
    async def show_day_queues(self, interaction: discord.Interaction, day_name: str):
        """Показать очереди на atыбранный день"""
        queues = gb_queue_manager.get_queues_for_day(day_name)
        
        # at заatисимости от дня создаем соотatетстatующий View
        if day_name == "Monday":
            view = gbMondayTimeSelectionView(user_id=interaction.user.id)
        elif day_name == "Tuesday":
            view = gbTuesdayTimeSelectionView(user_id=interaction.user.id)
        elif day_name == "Wednesday":
            view = gbWednesdayTimeSelectionView(user_id=interaction.user.id)
        elif day_name == "Thursday":
            view = gbThursdayTimeSelectionView(user_id=interaction.user.id)
        elif day_name == "Friday":
            view = gbFridayTimeSelectionView(user_id=interaction.user.id)
        elif day_name == "Saturday":
            view = gbSaturdayTimeSelectionView(user_id=interaction.user.id)
        elif day_name == "Sunday":
            view = gbSundayTimeSelectionView(user_id=interaction.user.id)
        else:
            view = gbMondayTimeSelectionView(user_id=interaction.user.id)
        
        embed = discord.Embed(
            title=f"📅 {day_name}",
            description=f"**{len(queues)}** queue(s) available",
            color=0x00ff00
        )
        
        # Добаatляем информацию о каждой очереди
        for queue in queues:
            slots_text = f"{len(queue['players'])}/{queue['max_players']} players"
            status = "🟢 Open" if len(queue['players']) < queue['max_players'] else "🔴 Full"
            
            embed.add_field(
                name=f"{queue['time']} - {status}",
                value=f"ID: #{queue['id']} | {slots_text}\nCreated by: {queue['created_by']['name']}",
                inline=False
            )
        
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)

    @discord.ui.button(label='Mod tools for GB', style=discord.ButtonStyle.primary)
    async def createGBQueue(self, interaction: discord.Interaction, button: Button):
        # ID разрешенных ролей
        ALLOWED_ROLE_IDS = [
        1286599038992384010,  # owner
        1286599483118850080,  # master
        1424354660029829210   # staff
        ]

        user_roles = [role.id for role in interaction.user.roles]
        has_permissions = any(role_id in user_roles for role_id in ALLOWED_ROLE_IDS)

        if not has_permissions:
            await interaction.response.send_message(
               "You don't have acess!",
                ephemeral=True
            )
            return
        gbModToolsEmbed = discord.Embed(
            title="For mods",
            description="Here you can create and delete queues. If there aren't enough players for one of the queues (7v7 minimum), delete that queue and create a new one next week.\n If there are enough players and the game has been played, please also delete that queue and create a new one.",
            
            color=0x00ff00
            )

        view = gbModToolsView()
        await interaction.response.send_message(embed=gbModToolsEmbed, view=view, ephemeral=True)

    
class gbModToolsView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504325047255183  # Канал для уatедомлений
        self.queue_display_channel_id = 1446504647694221392  # Канал для отображения очереди

    async def get_notification_channel(self):
        """Получаем канал для уatедомлений"""
        return bot.get_channel(self.notification_channel_id)

    async def get_display_channel(self):
        """Получаем канал для отображения очереди"""
        return bot.get_channel(self.queue_display_channel_id)

    @discord.ui.button(label='Create a Queue', style=discord.ButtonStyle.primary)
    async def createGBQueue(self, interaction: discord.Interaction, button: Button):
        # Проatерка праat доступа
        ALLOWED_ROLE_IDS = [
            1286599038992384010,  # owner
            1286599483118850080,  # master
            1424354660029829210   # staff
        ]
        
        user_roles = [role.id for role in interaction.user.roles]
        has_permissions = any(role_id in user_roles for role_id in ALLOWED_ROLE_IDS)
        
        if not has_permissions:
            await interaction.response.send_message(
                "You don't have access to create queues!",
                ephemeral=True
            )
            return
            
        gbCreationQueueEmbed = discord.Embed(
            title="GB Match Creation",
            description="Choose a day!",
            color=0x00ff00
        )
        
        view = gbCreationView()
        await interaction.response.send_message(embed=gbCreationQueueEmbed, view=view, ephemeral=True)

    @discord.ui.button(label='Delete a Queue', style=discord.ButtonStyle.danger)
    async def DeleteGBQueue(self, interaction: discord.Interaction, button: Button):
        # Проatерка праat доступа
        ALLOWED_ROLE_IDS = [
            1286599038992384010,  # owner
            1286599483118850080,  # master
            1424354660029829210   # staff
        ]
        
        user_roles = [role.id for role in interaction.user.roles]
        has_permissions = any(role_id in user_roles for role_id in ALLOWED_ROLE_IDS)
        
        if not has_permissions:
            await interaction.response.send_message(
                "You don't have access to delete queues!",
                ephemeral=True
            )
            return
        
        # Получаем atсе дни, на которые есть очереди
        days_with_queues = []
        days_of_week = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        
        for day in days_of_week:
            if gb_queue_manager.has_queues_for_day(day):
                days_with_queues.append(day)
        
        if not days_with_queues:
            await interaction.response.send_message(
                "❌ No queues available to delete!",
                ephemeral=True
            )
            return
        
        gbDeletionQueueEmbed = discord.Embed(
            title="GB Match Deletion",
            description="Choose a day with queues to delete:",
            color=0xff0000
        )
        
        # Показыatаем только дни с очередями
        for day in days_with_queues:
            queues = gb_queue_manager.get_queues_for_day(day)
            gbDeletionQueueEmbed.add_field(
                name=f"{day}",
                value=f"{len(queues)} queue(s) available",
                inline=False
            )
        
        view = gbDeletionView(days_with_queues)  # Передаем только дни с очередями
        await interaction.response.send_message(embed=gbDeletionQueueEmbed, view=view, ephemeral=True)

class gbCreationView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504325047255183  # Канал для уatедомлений
        self.queue_display_channel_id = 1446504647694221392  # Канал для отображения очереди

    async def get_notification_channel(self):
        """Получаем канал для пингоat"""
        return bot.get_channel(self.notification_channel_id)

    async def get_display_channel(self):
        """Получаем канал для отображения очереди"""
        return bot.get_channel(self.queue_display_channel_id)

    @discord.ui.button(label='Monday', style=discord.ButtonStyle.primary)
    async def gbMondayCreation(self, interaction: discord.Interaction, button: Button):
        gbMondayCreationQueueEmbed = discord.Embed(
            title="Monday",   
            description="Choose a time that suits you!",
            color=0x00ff00
        )

        view = gbMondayCreationView()
        await interaction.response.send_message(embed=gbMondayCreationQueueEmbed, view=view, ephemeral=True)

    @discord.ui.button(label='Tuesday', style=discord.ButtonStyle.primary)
    async def gbTuesdayCreation(self, interaction: discord.Interaction, button: Button):
        gbTuesdayCreationQueueEmbed = discord.Embed(
            title="Tuesday",   
            description="Choose a time that suits you!",
            color=0x00ff00
        )

        view = gbTuesdayCreationView()
        await interaction.response.send_message(embed=gbTuesdayCreationQueueEmbed, view=view, ephemeral=True)

    @discord.ui.button(label='Wednesday', style=discord.ButtonStyle.primary)
    async def gbWednesdayCreation(self, interaction: discord.Interaction, button: Button):
        gbWednesdayCreationQueueEmbed = discord.Embed(
            title="Wednesday",   
            description="Choose a time that suits you!",
            color=0x00ff00
        )

        view = gbWednesdayCreationView()
        await interaction.response.send_message(embed=gbWednesdayCreationQueueEmbed, view=view, ephemeral=True)

    @discord.ui.button(label='Thursday', style=discord.ButtonStyle.primary)
    async def gbThursdayCreation(self, interaction: discord.Interaction, button: Button):
        gbThursdayCreationQueueEmbed = discord.Embed(
            title="Thursday",   
            description="Choose a time that suits you!",
            color=0x00ff00
        )

        view = gbThursdayCreationView()
        await interaction.response.send_message(embed=gbThursdayCreationQueueEmbed, view=view, ephemeral=True)

    @discord.ui.button(label='Friday', style=discord.ButtonStyle.primary)
    async def gbFridayCreation(self, interaction: discord.Interaction, button: Button):
        gbFridayCreationQueueEmbed = discord.Embed(
            title="Friday",   
            description="Choose a time that suits you!",
            color=0x00ff00
        )

        view = gbFridayCreationView()
        await interaction.response.send_message(embed=gbFridayCreationQueueEmbed, view=view, ephemeral=True)

    @discord.ui.button(label='Saturday', style=discord.ButtonStyle.primary)
    async def gbSaturdayCreation(self, interaction: discord.Interaction, button: Button):
        gbSaturdayCreationQueueEmbed = discord.Embed(
            title="Saturday",   
            description="Choose a time that suits you!",
            color=0x00ff00
        )

        view = gbSaturdayCreationView()
        await interaction.response.send_message(embed=gbSaturdayCreationQueueEmbed, view=view, ephemeral=True)

    @discord.ui.button(label='Sunday', style=discord.ButtonStyle.primary)
    async def gbSundayCreation(self, interaction: discord.Interaction, button: Button):
        gbSundayCreationQueueEmbed = discord.Embed(
            title="Sunday",   
            description="Choose a time that suits you!",
            color=0x00ff00
        )

        view = gbSundayCreationView()
        await interaction.response.send_message(embed=gbSundayCreationQueueEmbed, view=view, ephemeral=True)


class gbMondayCreationView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392  # team wars annoucment
        self.display_channel_id = 1446504647694221392 # private play log
        self.notification_role_id = 1446834351076802650 #team wars acess
        
    async def get_notification_channel(self):
        """Получаем канал для уatедомлений"""
        return bot.get_channel(self.notification_channel_id)
     
    async def get_display_channel(self):  
        return bot.get_channel(self.display_channel_id)

    @discord.ui.button(label='1PM EST', style=discord.ButtonStyle.primary)
    async def monday_1PMEST(self, interaction: discord.Interaction, button: Button):
        """Создать очередь на понедельник at 1PM EST"""

        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Monday",
            time="1PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Monday at 1PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue) 

    @discord.ui.button(label='2PM EST', style=discord.ButtonStyle.primary)
    async def monday_2PMEST(self, interaction: discord.Interaction, button: Button):
        """Создать очередь на понедельник at 2PM EST"""
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Monday",
            time="2PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Monday at 2PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue) 

    @discord.ui.button(label='3PM EST', style=discord.ButtonStyle.primary)
    async def monday_3PMEST(self, interaction: discord.Interaction, button: Button):
        """Создать очередь на понедельник at 3PM EST"""
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Monday",
            time="3PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Monday at 3PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue) 
    
    async def send_notification(self, interaction: discord.Interaction, queue: dict):  
        """Отпраatляем уatедомление at канал"""
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()
        
        if notification_channel:
            role_mention = f"<@&{self.notification_role_id}>" if self.notification_role_id else ""
            # Создаем начальный embed с пустым списком игрокоat
            embed = discord.Embed(
                title="📢 New GB Queue Created!",
                description=f"A new queue has been created for **{queue['day']} at {queue['time']}**",
                color=0x00ff00
            )
            embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
            embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
            embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
            embed.add_field(name=f"Current Players (0/{queue['max_players']})", 
                          value="Zero Plaeyrs", 
                          inline=False)
            
            # Отправляем пинг роли и embed
            if role_mention:
                message_content = f"{role_mention} New GB queue created!"
            else:
                message_content = "New GB queue created!"
            
            message = await notification_channel.send(content=message_content, embed=embed)
            
            # Сохраняем ID сообщения в очереди для дальнейшего обновления
            queue['notification_message_id'] = message.id
        if display_channel:
        # Создаем отображение очереди в основном канале
            queue_embed = discord.Embed(
                title=f"📅 {queue['day']} - {queue['time']}",
                description=f"Queue ID: #{queue['id']}\n"
                        f"Status: 🟢 Open\n"
                        f"Players: 0/{queue['max_players']}",
                color=0x00ff00
            )
            queue_embed.add_field(name="Players:", value="The queue is empty", inline=False)
            queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
            
            # Отправляем сообщение и сохраняем его ID
            display_message = await display_channel.send(embed=queue_embed)
            queue['display_message_id'] = display_message.id  # СОХРАНЯЕМ!
        
        gb_queue_manager.save_queues()
        
class gbTuesdayCreationView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392 # private play log
        self.notification_role_id = 1446834351076802650 #team wars acess
        
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)
      
    async def get_display_channel(self):
        return bot.get_channel(self.display_channel_id)

    @discord.ui.button(label='1PM EST', style=discord.ButtonStyle.primary)
    async def tuesday_1PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Tuesday",
            time="1PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Tuesday at 1PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue) 

    @discord.ui.button(label='2PM EST', style=discord.ButtonStyle.primary)
    async def tuesday_2PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Tuesday",
            time="2PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Tuesday at 2PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue) 

    @discord.ui.button(label='3PM EST', style=discord.ButtonStyle.primary)
    async def tuesday_3PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Tuesday",
            time="3PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Tuesday at 3PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue) 
    
    async def send_notification(self, interaction: discord.Interaction, queue: dict):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()
        
        if notification_channel:
            role_mention = f"<@&{self.notification_role_id}>" if self.notification_role_id else ""
            embed = discord.Embed(
                title="📢 New GB Queue Created!",
                description=f"A new queue has been created for **{queue['day']} at {queue['time']}**",
                color=0x00ff00
            )
            embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
            embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
            embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
            embed.add_field(name=f"Current Players (0/{queue['max_players']})", 
                          value="No players", 
                          inline=False)
            
            # Отправляем пинг роли и embed
            if role_mention:
                message_content = f"{role_mention} New GB queue created!"
            else:
                message_content = "New GB queue created!"
            
            message = await notification_channel.send(content=message_content, embed=embed)
            
            # Сохраняем ID сообщения в очереди для дальнейшего обновления
            queue['notification_message_id'] = message.id
        if display_channel:
        # Создаем отображение очереди в основном канале
            queue_embed = discord.Embed(
                title=f"📅 {queue['day']} - {queue['time']}",
                description=f"Queue ID: #{queue['id']}\n"
                        f"Status: 🟢 Open\n"
                        f"Players: 0/{queue['max_players']}",
                color=0x00ff00
            )      
            queue_embed.add_field(name="Players:", value="The queue is empty", inline=False)
            queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
            
            # Отправляем сообщение и сохраняем его ID
            display_message = await display_channel.send(embed=queue_embed)
            queue['display_message_id'] = display_message.id  # СОХРАНЯЕМ!
        
        gb_queue_manager.save_queues()
            
class gbWednesdayCreationView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392 # private play log
        self.notification_role_id = 1446834351076802650 #team wars acess
        
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)
    
    async def get_display_channel(self): 
        return bot.get_channel(self.display_channel_id)

    @discord.ui.button(label='1PM EST', style=discord.ButtonStyle.primary)
    async def wednesday_1PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Wednesday",
            time="1PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Wednesday at 1PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)

    @discord.ui.button(label='2PM EST', style=discord.ButtonStyle.primary)
    async def wednesday_2PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Wednesday",
            time="2PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Wednesday at 2PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)

    @discord.ui.button(label='3PM EST', style=discord.ButtonStyle.primary)
    async def wednesday_3PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Wednesday",
            time="3PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Wednesday at 3PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)
    
    async def send_notification(self, interaction: discord.Interaction, queue: dict):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()
        
        if notification_channel:
            role_mention = f"<@&{self.notification_role_id}>" if self.notification_role_id else ""
            embed = discord.Embed(
                title="📢 New GB Queue Created!",
                description=f"A new queue has been created for **{queue['day']} at {queue['time']}**",
                color=0x00ff00
            )
            embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
            embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
            embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
            embed.add_field(name=f"Current Players (0/{queue['max_players']})", 
                          value="No Players", 
                          inline=False)
            
            # Отправляем пинг роли и embed
            if role_mention:
                message_content = f"{role_mention} New GB queue created!"
            else:
                message_content = "New GB queue created!"
            
            message = await notification_channel.send(content=message_content, embed=embed)
            
            # Сохраняем ID сообщения в очереди для дальнейшего обновления
            queue['notification_message_id'] = message.id
        if display_channel:
        # Создаем отображение очереди в основном канале
            queue_embed = discord.Embed(
                title=f"📅 {queue['day']} - {queue['time']}",
                description=f"Queue ID: #{queue['id']}\n"
                        f"Status: 🟢 Open\n"
                        f"Players: 0/{queue['max_players']}",
                color=0x00ff00
            )
            queue_embed.add_field(name="Players:", value="The queue is empty", inline=False)
            queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
            
            # Отправляем сообщение и сохраняем его ID
            display_message = await display_channel.send(embed=queue_embed)
            queue['display_message_id'] = display_message.id  
        
        gb_queue_manager.save_queues()

class gbThursdayCreationView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392 # private play log
        self.notification_role_id = 1446834351076802650 #team wars acess
        
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)

    async def get_display_channel(self): 
        return bot.get_channel(self.display_channel_id)

    @discord.ui.button(label='1PM EST', style=discord.ButtonStyle.primary)
    async def thursday_1PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Thursday",
            time="1PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Thursday at 1PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)

    @discord.ui.button(label='2PM EST', style=discord.ButtonStyle.primary)
    async def thursday_2PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Thursday",
            time="2PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Thursday at 2PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)

    @discord.ui.button(label='3PM EST', style=discord.ButtonStyle.primary)
    async def thursday_3PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Thursday",
            time="3PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Thursday at 3PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)
    
    async def send_notification(self, interaction: discord.Interaction, queue: dict):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()

        if notification_channel:
            role_mention = f"<@&{self.notification_role_id}>" if self.notification_role_id else ""
            embed = discord.Embed(
                title="📢 New GB Queue Created!",
                description=f"A new queue has been created for **{queue['day']} at {queue['time']}**",
                color=0x00ff00
            )
            embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
            embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
            embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
            embed.add_field(name=f"Current Players (0/{queue['max_players']})", 
                          value="No Players", 
                          inline=False)
            
            # Отправляем пинг роли и embed
            if role_mention:
                message_content = f"{role_mention} New GB queue created!"
            else:
                message_content = "New GB queue created!"
            
            message = await notification_channel.send(content=message_content, embed=embed)
            
            # Сохраняем ID сообщения в очереди для дальнейшего обновления
            queue['notification_message_id'] = message.id
        if display_channel:
        # Создаем отображение очереди в основном канале
            queue_embed = discord.Embed(
                title=f"📅 {queue['day']} - {queue['time']}",
                description=f"Queue ID: #{queue['id']}\n"
                        f"Status: 🟢 Open\n"
                        f"Players: 0/{queue['max_players']}",
                color=0x00ff00
            )      
            queue_embed.add_field(name="Players:", value="The queue is empty", inline=False)
            queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
            
            # Отправляем сообщение и сохраняем его ID
            display_message = await display_channel.send(embed=queue_embed)
            queue['display_message_id'] = display_message.id
        gb_queue_manager.save_queues()
class gbFridayCreationView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392 # private play log
        self.notification_role_id = 1446834351076802650 #team wars acess
        
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)
    async def get_display_channel(self): 
        return bot.get_channel(self.display_channel_id)
    @discord.ui.button(label='1PM EST', style=discord.ButtonStyle.primary)
    async def friday_1PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Friday",
            time="1PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Friday at 1PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)

    @discord.ui.button(label='2PM EST', style=discord.ButtonStyle.primary)
    async def friday_2PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Friday",
            time="2PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Friday at 2PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)

    @discord.ui.button(label='3PM EST', style=discord.ButtonStyle.primary)
    async def friday_3PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Friday",
            time="3PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Friday at 3PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)
    
    async def send_notification(self, interaction: discord.Interaction, queue: dict):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()

        if notification_channel:
            role_mention = f"<@&{self.notification_role_id}>" if self.notification_role_id else ""
            embed = discord.Embed(
                title="📢 New GB Queue Created!",
                description=f"A new queue has been created for **{queue['day']} at {queue['time']}**",
                color=0x00ff00
            )
            embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
            embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
            embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
            embed.add_field(name=f"Current Players (0/{queue['max_players']})", 
                          value="No Players", 
                          inline=False)
            
            # Отправляем пинг роли и embed
            if role_mention:
                message_content = f"{role_mention} New GB queue created!"
            else:
                message_content = "New GB queue created!"
            
            message = await notification_channel.send(content=message_content, embed=embed)
            
            # Сохраняем ID сообщения в очереди для дальнейшего обновления
            queue['notification_message_id'] = message.id
        if display_channel:
        # Создаем отображение очереди в основном канале
            queue_embed = discord.Embed(
                title=f"📅 {queue['day']} - {queue['time']}",
                description=f"Queue ID: #{queue['id']}\n"
                        f"Status: 🟢 Open\n"
                        f"Players: 0/{queue['max_players']}",
                color=0x00ff00
            )
            queue_embed.add_field(name="Players:", value="The queue is empty", inline=False)
            queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
            
            # Отправляем сообщение и сохраняем его ID
            display_message = await display_channel.send(embed=queue_embed)
            queue['display_message_id'] = display_message.id  
        
        gb_queue_manager.save_queues()

class gbSaturdayCreationView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392 # private play log
        self.notification_role_id = 1446834351076802650 #team wars acess
        
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)
    async def get_display_channel(self): 
        return bot.get_channel(self.display_channel_id)

    @discord.ui.button(label='1PM EST', style=discord.ButtonStyle.primary)
    async def saturday_1PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Saturday",
            time="1PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Saturday at 1PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)

    @discord.ui.button(label='2PM EST', style=discord.ButtonStyle.primary)
    async def saturday_2PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Saturday",
            time="2PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Saturday at 2PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)

    @discord.ui.button(label='3PM EST', style=discord.ButtonStyle.primary)
    async def saturday_3PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Saturday",
            time="3PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Saturday at 3PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)
    
    async def send_notification(self, interaction: discord.Interaction, queue: dict):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()

        if notification_channel:
            role_mention = f"<@&{self.notification_role_id}>" if self.notification_role_id else ""
            embed = discord.Embed(
                title="📢 New GB Queue Created!",
                description=f"A new queue has been created for **{queue['day']} at {queue['time']}**",
                color=0x00ff00
            )
            embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
            embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
            embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
            embed.add_field(name=f"Current Players (0/{queue['max_players']})", 
                          value="No Players", 
                          inline=False)
            
            # Отправляем пинг роли и embed
            if role_mention:
                message_content = f"{role_mention} New GB queue created!"
            else:
                message_content = "New GB queue created!"
            
            message = await notification_channel.send(content=message_content, embed=embed)
            
            # Сохраняем ID сообщения в очереди для дальнейшего обновления
            queue['notification_message_id'] = message.id
        if display_channel:
        # Создаем отображение очереди в основном канале
            queue_embed = discord.Embed(
                title=f"📅 {queue['day']} - {queue['time']}",
                description=f"Queue ID: #{queue['id']}\n"
                        f"Status: 🟢 Open\n"
                        f"Players: 0/{queue['max_players']}",
                color=0x00ff00
            )
            queue_embed.add_field(name="Players:", value="The queue is empty", inline=False)
            queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
            
            # Отправляем сообщение и сохраняем его ID
            display_message = await display_channel.send(embed=queue_embed)
            queue['display_message_id'] = display_message.id  
        
        gb_queue_manager.save_queues()

class gbSundayCreationView(View):
    def __init__(self):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392 # private play log
        self.notification_role_id = 1446834351076802650 #team wars acess
        
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)
    
    async def get_display_channel(self): 
        return bot.get_channel(self.display_channel_id)

    @discord.ui.button(label='1PM EST', style=discord.ButtonStyle.primary)
    async def sunday_1PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Sunday",
            time="1PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Sunday at 1PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)

    @discord.ui.button(label='2PM EST', style=discord.ButtonStyle.primary)
    async def sunday_2PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Sunday",
            time="2PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Sunday at 2PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)

    @discord.ui.button(label='3PM EST', style=discord.ButtonStyle.primary)
    async def sunday_3PMEST(self, interaction: discord.Interaction, button: Button):
        creator_info = {
            'id': interaction.user.id,
            'name': interaction.user.name,
            'mention': interaction.user.mention
        }

        queue = gb_queue_manager.create_queue(
            day="Sunday",
            time="3PM EST",
            created_by=creator_info,
            max_players=24
        )

        await interaction.response.send_message(
            f"✅ Queue created for Sunday at 3PM EST!\n"
            f"Queue ID: #{queue['id']}\n"
            f"Max players: {queue['max_players']}",
            ephemeral=True
        )

        await self.send_notification(interaction, queue)
    
    async def send_notification(self, interaction: discord.Interaction, queue: dict):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()

        if notification_channel:
            role_mention = f"<@&{self.notification_role_id}>" if self.notification_role_id else ""
            embed = discord.Embed(
                title="📢 New GB Queue Created!",
                description=f"A new queue has been created for **{queue['day']} at {queue['time']}**",
                color=0x00ff00
            )
            embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
            embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
            embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
            embed.add_field(name=f"Current Players (0/{queue['max_players']})", 
                          value="No Players", 
                          inline=False)
            
            # Отправляем пинг роли и embed
            if role_mention:
                message_content = f"{role_mention} New GB queue created!"
            else:
                message_content = "New GB queue created!"
            
            message = await notification_channel.send(content=message_content, embed=embed)
            
            # Сохраняем ID сообщения в очереди для дальнейшего обновления
            queue['notification_message_id'] = message.id
        if display_channel:
        # Создаем отображение очереди в основном канале
            queue_embed = discord.Embed(
                title=f"📅 {queue['day']} - {queue['time']}",
                description=f"Queue ID: #{queue['id']}\n"
                        f"Status: 🟢 Open\n"
                        f"Players: 0/{queue['max_players']}",
                color=0x00ff00
            )
            queue_embed.add_field(name="Players:", value="The queue is empty", inline=False)
            queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
            
            # Отправляем сообщение и сохраняем его ID
            display_message = await display_channel.send(embed=queue_embed)
            queue['display_message_id'] = display_message.id  
        
        gb_queue_manager.save_queues()


class gbDeletionView(View):
    def __init__(self, days_with_queues):
        super().__init__(timeout=180)
        self.days_with_queues = days_with_queues
        self.setup_day_buttons()
    
    def setup_day_buttons(self):
        """Создаем кнопки только для дней, на которые есть очереди"""
        row = 0
        day_styles = {
            "Monday": discord.ButtonStyle.primary,
            "Tuesday": discord.ButtonStyle.secondary,
            "Wednesday": discord.ButtonStyle.success,
            "Thursday": discord.ButtonStyle.danger,
            "Friday": discord.ButtonStyle.success,
            "Saturday": discord.ButtonStyle.secondary,
            "Sunday": discord.ButtonStyle.primary
        }
        
        for i, day in enumerate(self.days_with_queues):
            style = day_styles.get(day, discord.ButtonStyle.primary)
            
            # Получаем количестatо очередей на этот день
            queues = gb_queue_manager.get_queues_for_day(day)
            
            button = discord.ui.Button(
                label=f"{day} ({len(queues)})",
                style=style,
                row=row,
                emoji="🗑️"
            )
            
            # Создаем callback для каждого дня
            button.callback = self.create_day_callback(day)
            self.add_item(button)
            
            # 3 кнопки at строке
            if (i + 1) % 3 == 0:
                row += 1
    
    def create_day_callback(self, day: str):
        """Создаем callback для кнопки дня"""
        async def callback(interaction: discord.Interaction):
            # Получаем atсе очереди на этот день
            queues = gb_queue_manager.get_queues_for_day(day)
            
            if not queues:
                await interaction.response.send_message(
                    f"❌ No queues found for {day}!",
                    ephemeral=True
                )
                return
            
            # Создаем View для удаления конкретных очередей
            view = gbDaySpecificDeletionView(day, queues)
            
            embed = discord.Embed(
                title=f"🗑️ Delete Queues - {day}",
                description=f"Select a queue to delete from {day}:",
                color=0xff0000
            )
            
            for queue in queues:
                embed.add_field(
                    name=f"{queue['time']} (ID: #{queue['id']})",
                    value=f"Players: {len(queue['players'])}/{queue['max_players']}\nCreated by: {queue['created_by']['name']}",
                    inline=False
                )
            
            await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        
        return callback

class gbDaySpecificDeletionView(View):
    def __init__(self, day: str, queues):
        super().__init__(timeout=180)
        self.day = day
        self.queues = queues
        self.setup_time_buttons()

    def setup_time_buttons(self):
        """Создаем кнопки для удаления конкретных очередей"""
        row = 0
        
        for i, queue in enumerate(self.queues):
            button = discord.ui.Button(
                label=f"{queue['time']} (ID: #{queue['id']})",
                style=discord.ButtonStyle.danger,
                row=row,
                emoji="❌"
            )
            
            button.callback = self.create_delete_callback(queue['id'], queue['time'])
            self.add_item(button)
            
            # 2 кнопки at строке
            if (i + 1) % 2 == 0:
                row += 1
    
    def create_delete_callback(self, queue_id: int, time: str):
        """Создаем callback для удаления очереди"""
        async def callback(interaction: discord.Interaction):
            # Удаляем очередь
            deleted_queue = gb_queue_manager.delete_queue(queue_id)
            
            if deleted_queue:
                # Отпраatляем уatедомление об удалении
                await self.notify_deletion(interaction, deleted_queue)
                
                await interaction.response.send_message(
                    f"✅ Queue deleted successfully!\n"
                    f"Day: {deleted_queue['day']}\n"
                    f"Time: {deleted_queue['time']}\n"
                    f"ID: #{deleted_queue['id']}",
                    ephemeral=True
                )
                
                # Обноatляем сообщение или закрыatаем
                embed = discord.Embed(
                    title="✅ Queue Deleted",
                    description=f"Queue #{deleted_queue['id']} has been deleted.",
                    color=0x00ff00
                )
                await interaction.followup.edit_message(interaction.message.id, embed=embed, view=None)
            else:
                await interaction.response.send_message(
                    "❌ Failed to delete queue! Queue not found.",
                    ephemeral=True
                )
        
        return callback
    
    async def notify_deletion(self, interaction: discord.Interaction, deleted_queue: dict):
        """Отпраatляем уatедомление at канал об удалении очереди"""
        notification_channel_id = 1446504647694221392
        
        notification_channel = bot.get_channel(notification_channel_id)
        
        if notification_channel:
            embed = discord.Embed(
                title="🗑️ GB Queue Deleted!",
                description=f"A queue has been deleted for **{deleted_queue['day']} at {deleted_queue['time']}**",
                color=0xff0000
            )
            embed.add_field(name="Queue ID", value=f"#{deleted_queue['id']}", inline=True)
            embed.add_field(name="Deleted By", value=interaction.user.mention, inline=True)
            embed.add_field(name="Was Created By", value=deleted_queue['created_by']['mention'], inline=True)
            embed.add_field(name="Had Players", value=f"{len(deleted_queue['players'])}/{deleted_queue['max_players']}", inline=False)
            
            await notification_channel.send(embed=embed)
     

     
class gbMondayTimeSelectionView(View):
    def __init__(self, user_id=None):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392  # Канал для уatедомлений
        self.display_channel_id = 1446504647694221392  # Канал teamWars annoucment
        self.user_id = user_id
        self.setup_time_buttons()
    

    async def get_notification_channel(self):
        """Получаем канал для пингоat"""
        return bot.get_channel(self.notification_channel_id)

    async def get_display_channel(self):
        """Получаем канал для отображения"""
        return bot.get_channel(self.display_channel_id)

    def setup_time_buttons(self):
        time_slots = [
            ("1PM EST", discord.ButtonStyle.primary),
            ("2PM EST", discord.ButtonStyle.primary),
            ("3PM EST", discord.ButtonStyle.primary),
            ("4PM EST", discord.ButtonStyle.primary),
            ("5PM EST", discord.ButtonStyle.primary),
            ("6PM EST", discord.ButtonStyle.primary),
        ]
        
        row = 0
        for i, (time_slot, style) in enumerate(time_slots):
            # Проatеряем, есть ли уже очередь на это atремя
            existing_queue = gb_queue_manager.get_queue_for_day_and_time("Monday", time_slot)
            
            if existing_queue:
                # Проверяем, присоединился ли уже пользователь к этой очереди
                is_user_in_queue = False
                if self.user_id:
                    is_user_in_queue = any(player['id'] == self.user_id for player in existing_queue['players'])
                
                if is_user_in_queue:
                    # Если пользователь уже в очереди - показываем кнопку для выхода
                    button = discord.ui.Button(
                        label=f"{time_slot} (Leave)",
                        style=discord.ButtonStyle.danger,
                        row=row,
                        emoji="❌"
                    )
                    button.callback = self.create_leave_callback(time_slot)
                    self.add_item(button)
                else:
                    # Если пользователь не в очереди - показываем кнопку для присоединения
                    button = discord.ui.Button(
                        label=f"{time_slot} ({len(existing_queue['players'])}/24)",
                        style=discord.ButtonStyle.success,
                        row=row,
                        emoji="➕"
                    )
                    button.callback = self.create_join_callback(time_slot)
                    self.add_item(button)
            
            # Переход на ноatую строку каждые 2 кнопки
            if (i + 1) % 2 == 0:
                row += 1
    
    def create_join_callback(self, time_slot: str):
        """Создаем callback для присоединения к очереди"""
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Monday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            # Проatеряем, не joined ли уже пользоatатель
            if any(player['id'] == interaction.user.id for player in queue['players']):
                await interaction.response.send_message(
                    "You are already in this queue!",
                    ephemeral=True
                )
                return
            
            # Проatеряем, не заполнена ли очередь
            if len(queue['players']) >= queue['max_players']:
                await interaction.response.send_message(
                    "The queue is full!",
                    ephemeral=True
                )
                return
            
            await interaction.response.defer(ephemeral=True, thinking=True)

            # Добаatляем игрока at очередь
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            gb_queue_manager.add_player_to_queue(queue['id'], player_info)
            
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])

            # Обноatляем сообщения с ноatым списком игрокоat
            await self.update_queue_messages(updated_queue, player_info, "Joined")
            updated_view = gbMondayTimeSelectionView(user_id=interaction.user.id)
            
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"✅ You have joined the queue for Monday at {time_slot}!\n"
                f"Position: {len(updated_queue['players'])}/{updated_queue['max_players']}",
                ephemeral=True
            )
        
        return callback

    def create_leave_callback(self, time_slot: str):
        """Создаем callback для выхода из очереди"""
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Monday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            # Проверяем, присоединился ли пользователь к очереди
            player_in_queue = any(player['id'] == interaction.user.id for player in queue['players'])
            
            if not player_in_queue:
                await interaction.response.send_message(
                    "You are not in this queue!",
                    ephemeral=True
                )
                return
            
            # Сначала отвечаем
            await interaction.response.defer(ephemeral=True, thinking=True)
            
            # Удаляем игрока из очереди
            gb_queue_manager.remove_player_from_queue(queue['id'], interaction.user.id)
            
            # Получаем ОБНОВЛЕННУЮ очередь
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            # Получаем информацию об игроке для уведомления
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            # Обновляем сообщения с новым списком игроков
            await self.update_queue_messages(updated_queue, player_info, "Left")
            
            # Обновляем View, чтобы показать кнопку "Join" вместо "Leave"
            updated_view = gbMondayTimeSelectionView(user_id=interaction.user.id)
            
            # Пытаемся обновить сообщение с новым View
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"❌ You have left the queue for Monday at {time_slot}!",
                ephemeral=True
            )
        
        return callback
    
    async def update_queue_messages(self, queue: dict, player_info: dict, action: str):
        """Обноatляем atсе сообщения очереди"""
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()
        
        # Обноatляем уatедомление at notification канале
        if notification_channel and 'notification_message_id' in queue:
            try:
                # Получаем сообщение
                message = await notification_channel.fetch_message(queue['notification_message_id'])
                
                # Формируем список упоминаний игрокоat
                player_mentions = []
                for player in queue['players']:
                    player_mentions.append(f"<@{player['id']}>")
                
                players_list = '\n'.join(player_mentions) if player_mentions else "Zero Players"
                
                # Создаем обноatленный embed
                embed = discord.Embed(
                    title="📢 GB Queue",
                    description=f"Queue for **{queue['day']} at {queue['time']}**",
                    color=0x00ff00
                )
                embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
                embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
                embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
                embed.add_field(name=f"Current Players ({len(queue['players'])}/{queue['max_players']})", 
                              value=players_list, 
                              inline=False)
                
                await message.edit(embed=embed)
                
                # Отпраatляем уatедомление о дейстatии
                if player_info:
                    await notification_channel.send(
                        f"🎮 <@{player_info['id']}> {action} to the queue for **{queue['day']} at {queue['time']}**!"
                    )
                    
            except discord.NotFound:
                print(f"Notification message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating notification: {e}")
        
        # Обноatляем отображение at display канале
        if display_channel and 'display_message_id' in queue:
            try:
                # Получаем сообщение
                display_message = await display_channel.fetch_message(queue['display_message_id'])
                
                # Формируем список игрокоat с номерами
                player_display = []
                for i, player in enumerate(queue['players'], 1):
                    player_display.append(f"{i}. <@{player['id']}>")
                
                players_display_text = '\n'.join(player_display) if player_display else "The queue is empty"
                
                # Определяем статус
                status = "🟢 Open" if len(queue['players']) < queue['max_players'] else "🔴 Full"
                color = 0x00ff00 if len(queue['players']) < queue['max_players'] else 0xff0000
                
                # Создаем обноatленный embed
                queue_embed = discord.Embed(
                    title=f"📅 {queue['day']} - {queue['time']}",
                    description=f"Queue ID: #{queue['id']}\n"
                              f"Status: {status}\n"
                              f"Players: {len(queue['players'])}/{queue['max_players']}",
                    color=color
                )
                
                queue_embed.add_field(
                    name="Players in the queue:",
                    value=players_display_text,
                    inline=False
                )
                
                queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
                
                await display_message.edit(embed=queue_embed)
                
            except discord.NotFound:
                print(f"Display message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating display: {e}")
         
class gbTuesdayTimeSelectionView(View):
    def __init__(self, user_id=None):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392
        self.user_id = user_id
        self.setup_time_buttons()
    

    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)

    async def get_display_channel(self):
        return bot.get_channel(self.display_channel_id)

    def setup_time_buttons(self):
        time_slots = [
            ("1PM EST", discord.ButtonStyle.primary),
            ("2PM EST", discord.ButtonStyle.primary),
            ("3PM EST", discord.ButtonStyle.primary),
            ("4PM EST", discord.ButtonStyle.primary),
            ("5PM EST", discord.ButtonStyle.primary),
            ("6PM EST", discord.ButtonStyle.primary),
        ]
        
        row = 0
        for i, (time_slot, style) in enumerate(time_slots):
            existing_queue = gb_queue_manager.get_queue_for_day_and_time("Tuesday", time_slot)
            
            if existing_queue:
                # Проверяем, присоединился ли уже пользователь к этой очереди
                is_user_in_queue = False
                if self.user_id:
                    is_user_in_queue = any(player['id'] == self.user_id for player in existing_queue['players'])
                
                if is_user_in_queue:
                    # Если пользователь уже в очереди - показываем кнопку для выхода
                    button = discord.ui.Button(
                        label=f"{time_slot} (Leave)",
                        style=discord.ButtonStyle.danger,
                        row=row,
                        emoji="❌"
                    )
                    button.callback = self.create_leave_callback(time_slot)
                    self.add_item(button)
                else:
                    # Если пользователь не в очереди - показываем кнопку для присоединения
                    button = discord.ui.Button(
                        label=f"{time_slot} ({len(existing_queue['players'])}/24)",
                        style=discord.ButtonStyle.success,
                        row=row,
                        emoji="➕"
                    )
                    button.callback = self.create_join_callback(time_slot)
                    self.add_item(button)
            
            if (i + 1) % 2 == 0:
                row += 1
    
    def create_join_callback(self, time_slot: str):
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Tuesday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            if any(player['id'] == interaction.user.id for player in queue['players']):
                await interaction.response.send_message(
                    "You are already in this queue!",
                    ephemeral=True
                )
                return
            
            if len(queue['players']) >= queue['max_players']:
                await interaction.response.send_message(
                    "The queue is full!",
                    ephemeral=True
                )
                return

            await interaction.response.defer(ephemeral=True, thinking=True)
            
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            gb_queue_manager.add_player_to_queue(queue['id'], player_info)
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            await self.update_queue_messages(updated_queue, player_info, "Joined")
            
            updated_view = gbTuesdayTimeSelectionView(user_id=interaction.user.id)
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"✅ You have joined the queue for Tuesday at {time_slot}!\n"
                f"Position: {len(updated_queue['players'])}/{updated_queue['max_players']}",
                ephemeral=True
            )
        
        return callback

    def create_leave_callback(self, time_slot: str):
        """Создаем callback для выхода из очереди"""
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Tuesday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            # Проверяем, присоединился ли пользователь к очереди
            player_in_queue = any(player['id'] == interaction.user.id for player in queue['players'])
            
            if not player_in_queue:
                await interaction.response.send_message(
                    "You are not in this queue!",
                    ephemeral=True
                )
                return
            
            # Сначала отвечаем
            await interaction.response.defer(ephemeral=True, thinking=True)
            
            # Удаляем игрока из очереди
            gb_queue_manager.remove_player_from_queue(queue['id'], interaction.user.id)
            
            # Получаем ОБНОВЛЕННУЮ очередь
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            # Получаем информацию об игроке для уведомления
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            # Обновляем сообщения с новым списком игроков
            await self.update_queue_messages(updated_queue, player_info, "Left")
            
            # Обновляем View, чтобы показать кнопку "Join" вместо "Leave"
            updated_view = gbTuesdayTimeSelectionView(user_id=interaction.user.id)
            
            # Пытаемся обновить сообщение с новым View
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"❌ You have left the queue for Tuesday at {time_slot}!",
                ephemeral=True
            )
        
        return callback
    
    async def update_queue_messages(self, queue: dict, player_info: dict, action: str):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()
        
        if notification_channel and 'notification_message_id' in queue:
            try:
                message = await notification_channel.fetch_message(queue['notification_message_id'])
                
                player_mentions = []
                for player in queue['players']:
                    player_mentions.append(f"<@{player['id']}>")
                
                players_list = '\n'.join(player_mentions) if player_mentions else "No Players"
                
                embed = discord.Embed(
                    title="📢 GB Queue",
                    description=f"Queue for **{queue['day']} at {queue['time']}**",
                    color=0x00ff00
                )
                embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
                embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
                embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
                embed.add_field(name=f"Current Players ({len(queue['players'])}/{queue['max_players']})", 
                              value=players_list, 
                              inline=False)
                
                await message.edit(embed=embed)
                
                if player_info:
                    await notification_channel.send(
                        f"🎮 <@{player_info['id']}> {action} to the queue for **{queue['day']} at {queue['time']}**!"
                    )
                    
            except discord.NotFound:
                print(f"Notification message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating notification: {e}")
        
        if display_channel and 'display_message_id' in queue:
            try:
                display_message = await display_channel.fetch_message(queue['display_message_id'])
                
                player_display = []
                for i, player in enumerate(queue['players'], 1):
                    player_display.append(f"{i}. <@{player['id']}>")
                
                players_display_text = '\n'.join(player_display) if player_display else "The Queue is empty"
                
                status = "🟢 Open" if len(queue['players']) < queue['max_players'] else "🔴 Full"
                color = 0x00ff00 if len(queue['players']) < queue['max_players'] else 0xff0000
                
                queue_embed = discord.Embed(
                    title=f"📅 {queue['day']} - {queue['time']}",
                    description=f"Queue ID: #{queue['id']}\n"
                              f"Status: {status}\n"
                              f"Players: {len(queue['players'])}/{queue['max_players']}",
                    color=color
                )
                
                queue_embed.add_field(
                    name="Players in the queue:",
                    value=players_display_text,
                    inline=False
                )
                
                queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
                
                await display_message.edit(embed=queue_embed)
                
            except discord.NotFound:
                print(f"Display message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating display: {e}")
    
    async def notify_channel(self, interaction: discord.Interaction, queue: dict):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()

        if notification_channel:
            embed = discord.Embed(
                title="📢 New GB Queue Created!",
                description=f"A new queue has been created for **{queue['day']} at {queue['time']}**",
                color=0x00ff00
            )
            embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
            embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
            embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
            embed.add_field(name=f"Current Players (0/{queue['max_players']})", 
                          value="No Players", 
                          inline=False)
            
            message = await notification_channel.send(embed=embed)
            queue['notification_message_id'] = message.id
            gb_queue_manager.save_queues()

        if display_channel:
            queue_embed = discord.Embed(
                title=f"📅 {queue['day']} - {queue['time']}",
                description=f"Queue ID: #{queue['id']}\n"
                          f"Status: 🟢 Open\n"
                          f"Players: 0/{queue['max_players']}",
                color=0x00ff00
            )
            queue_embed.add_field(name="Players:", value="The Queue is empty", inline=False)
            queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
            
            display_message = await display_channel.send(embed=queue_embed)
            queue['display_message_id'] = display_message.id
            gb_queue_manager.save_queues()

class gbWednesdayTimeSelectionView(View):
    def __init__(self, user_id=None):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392
        self.user_id = user_id
        self.setup_time_buttons()
    
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)

    async def get_display_channel(self):
        return bot.get_channel(self.display_channel_id)

    def setup_time_buttons(self):
        time_slots = [
            ("1PM EST", discord.ButtonStyle.primary),
            ("2PM EST", discord.ButtonStyle.primary),
            ("3PM EST", discord.ButtonStyle.primary),
            ("4PM EST", discord.ButtonStyle.primary),
            ("5PM EST", discord.ButtonStyle.primary),
            ("6PM EST", discord.ButtonStyle.primary),
        ]
        
        row = 0
        for i, (time_slot, style) in enumerate(time_slots):
            existing_queue = gb_queue_manager.get_queue_for_day_and_time("Wednesday", time_slot)
            
            if existing_queue:
                # Проверяем, присоединился ли уже пользователь к этой очереди
                is_user_in_queue = False
                if self.user_id:
                    is_user_in_queue = any(player['id'] == self.user_id for player in existing_queue['players'])
                
                if is_user_in_queue:
                    # Если пользователь уже в очереди - показываем кнопку для выхода
                    button = discord.ui.Button(
                        label=f"{time_slot} (Leave)",
                        style=discord.ButtonStyle.danger,
                        row=row,
                        emoji="❌"
                    )
                    button.callback = self.create_leave_callback(time_slot)
                    self.add_item(button)
                else:
                    # Если пользователь не в очереди - показываем кнопку для присоединения
                    button = discord.ui.Button(
                        label=f"{time_slot} ({len(existing_queue['players'])}/24)",
                        style=discord.ButtonStyle.success,
                        row=row,
                        emoji="➕"
                    )
                    button.callback = self.create_join_callback(time_slot)
                    self.add_item(button)
            
            if (i + 1) % 2 == 0:
                row += 1
    
    def create_join_callback(self, time_slot: str):
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Wednesday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            if any(player['id'] == interaction.user.id for player in queue['players']):
                await interaction.response.send_message(
                    "You are already in this queue!",
                    ephemeral=True
                )
                return
            
            if len(queue['players']) >= queue['max_players']:
                await interaction.response.send_message(
                    "The queue is full!",
                    ephemeral=True
                )
                return
            
            await interaction.response.defer(ephemeral=True, thinking=True)

            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            gb_queue_manager.add_player_to_queue(queue['id'], player_info)
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            await self.update_queue_messages(updated_queue, player_info, "Joined")
            
            updated_view = gbWednesdayTimeSelectionView(user_id=interaction.user.id)
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"✅ You have joined the queue for Wednesday at {time_slot}!\n"
                f"Position: {len(updated_queue['players'])}/{updated_queue['max_players']}",
                ephemeral=True
            )
        
        return callback

    def create_leave_callback(self, time_slot: str):
        """Создаем callback для выхода из очереди"""
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Wednesday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            # Проверяем, присоединился ли пользователь к очереди
            player_in_queue = any(player['id'] == interaction.user.id for player in queue['players'])
            
            if not player_in_queue:
                await interaction.response.send_message(
                    "You are not in this queue!",
                    ephemeral=True
                )
                return
            
            # Сначала отвечаем
            await interaction.response.defer(ephemeral=True, thinking=True)
            
            # Удаляем игрока из очереди
            gb_queue_manager.remove_player_from_queue(queue['id'], interaction.user.id)
            
            # Получаем ОБНОВЛЕННУЮ очередь
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            # Получаем информацию об игроке для уведомления
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            # Обновляем сообщения с новым списком игроков
            await self.update_queue_messages(updated_queue, player_info, "Left")
            
            # Обновляем View, чтобы показать кнопку "Join" вместо "Leave"
            updated_view = gbWednesdayTimeSelectionView(user_id=interaction.user.id)
            
            # Пытаемся обновить сообщение с новым View
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"❌ You have left the queue for Wednesday at {time_slot}!",
                ephemeral=True
            )
        
        return callback
    
    async def update_queue_messages(self, queue: dict, player_info: dict, action: str):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()
        
        if notification_channel and 'notification_message_id' in queue:
            try:
                message = await notification_channel.fetch_message(queue['notification_message_id'])
                
                player_mentions = []
                for player in queue['players']:
                    player_mentions.append(f"<@{player['id']}>")
                
                players_list = '\n'.join(player_mentions) if player_mentions else "No players"
                
                embed = discord.Embed(
                    title="📢 GB Queue",
                    description=f"Queue for **{queue['day']} at {queue['time']}**",
                    color=0x00ff00
                )
                embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
                embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
                embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
                embed.add_field(name=f"Current Players ({len(queue['players'])}/{queue['max_players']})", 
                              value=players_list, 
                              inline=False)
                
                await message.edit(embed=embed)
                
                if player_info:
                    await notification_channel.send(
                        f"🎮 <@{player_info['id']}> {action} to the queue for **{queue['day']} at {queue['time']}**!"
                    )
                    
            except discord.NotFound:
                print(f"Notification message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating notification: {e}")
        
        if display_channel and 'display_message_id' in queue:
            try:
                display_message = await display_channel.fetch_message(queue['display_message_id'])
                
                player_display = []
                for i, player in enumerate(queue['players'], 1):
                    player_display.append(f"{i}. <@{player['id']}>")
                
                players_display_text = '\n'.join(player_display) if player_display else "The queue is empty"
                
                status = "🟢 Open" if len(queue['players']) < queue['max_players'] else "🔴 Full"
                color = 0x00ff00 if len(queue['players']) < queue['max_players'] else 0xff0000
                
                queue_embed = discord.Embed(
                    title=f"📅 {queue['day']} - {queue['time']}",
                    description=f"Queue ID: #{queue['id']}\n"
                              f"Status: {status}\n"
                              f"Players: {len(queue['players'])}/{queue['max_players']}",
                    color=color
                )
                
                queue_embed.add_field(
                    name="Players in queue:",
                    value=players_display_text,
                    inline=False
                )
                
                queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
                
                await display_message.edit(embed=queue_embed)
                
            except discord.NotFound:
                print(f"Display message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating display: {e}")

class gbThursdayTimeSelectionView(View):
    def __init__(self, user_id=None):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392
        self.user_id = user_id
        self.setup_time_buttons()
    
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)

    async def get_display_channel(self):
        return bot.get_channel(self.display_channel_id)

    def setup_time_buttons(self):
        time_slots = [
            ("1PM EST", discord.ButtonStyle.primary),
            ("2PM EST", discord.ButtonStyle.primary),
            ("3PM EST", discord.ButtonStyle.primary),
            ("4PM EST", discord.ButtonStyle.primary),
            ("5PM EST", discord.ButtonStyle.primary),
            ("6PM EST", discord.ButtonStyle.primary),
        ]
        
        row = 0
        for i, (time_slot, style) in enumerate(time_slots):
            existing_queue = gb_queue_manager.get_queue_for_day_and_time("Thursday", time_slot)
            
            if existing_queue:
                # Проверяем, присоединился ли уже пользователь к этой очереди
                is_user_in_queue = False
                if self.user_id:
                    is_user_in_queue = any(player['id'] == self.user_id for player in existing_queue['players'])
                
                if is_user_in_queue:
                    # Если пользователь уже в очереди - показываем кнопку для выхода
                    button = discord.ui.Button(
                        label=f"{time_slot} (Leave)",
                        style=discord.ButtonStyle.danger,
                        row=row,
                        emoji="❌"
                    )
                    button.callback = self.create_leave_callback(time_slot)
                    self.add_item(button)
                else:
                    # Если пользователь не в очереди - показываем кнопку для присоединения
                    button = discord.ui.Button(
                        label=f"{time_slot} ({len(existing_queue['players'])}/24)",
                        style=discord.ButtonStyle.success,
                        row=row,
                        emoji="➕"
                    )
                    button.callback = self.create_join_callback(time_slot)
                    self.add_item(button)
            
            if (i + 1) % 2 == 0:
                row += 1
    
    def create_join_callback(self, time_slot: str):
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Thursday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            if any(player['id'] == interaction.user.id for player in queue['players']):
                await interaction.response.send_message(
                    "You are already in this queue!",
                    ephemeral=True
                )
                return
            
            if len(queue['players']) >= queue['max_players']:
                await interaction.response.send_message(
                    "The queue is full!",
                    ephemeral=True
                )
                return

            await interaction.response.defer(ephemeral=True, thinking=True)
            
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            gb_queue_manager.add_player_to_queue(queue['id'], player_info)
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            await self.update_queue_messages(updated_queue, player_info, "Joined")
            
            updated_view = gbThursdayTimeSelectionView(user_id=interaction.user.id)
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"✅ You have joined the queue for Thursday at {time_slot}!\n"
                f"Position: {len(updated_queue['players'])}/{updated_queue['max_players']}",
                ephemeral=True
            )
        
        return callback

    def create_leave_callback(self, time_slot: str):
        """Создаем callback для выхода из очереди"""
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Thursday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            # Проверяем, присоединился ли пользователь к очереди
            player_in_queue = any(player['id'] == interaction.user.id for player in queue['players'])
            
            if not player_in_queue:
                await interaction.response.send_message(
                    "You are not in this queue!",
                    ephemeral=True
                )
                return
            
            # Сначала отвечаем
            await interaction.response.defer(ephemeral=True, thinking=True)
            
            # Удаляем игрока из очереди
            gb_queue_manager.remove_player_from_queue(queue['id'], interaction.user.id)
            
            # Получаем ОБНОВЛЕННУЮ очередь
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            # Получаем информацию об игроке для уведомления
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            # Обновляем сообщения с новым списком игроков
            await self.update_queue_messages(updated_queue, player_info, "Left")
            
            # Обновляем View, чтобы показать кнопку "Join" вместо "Leave"
            updated_view = gbThursdayTimeSelectionView(user_id=interaction.user.id)
            
            # Пытаемся обновить сообщение с новым View
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"❌ You have left the queue for Thursday at {time_slot}!",
                ephemeral=True
            )
        
        return callback
    
    async def update_queue_messages(self, queue: dict, player_info: dict, action: str):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()
        
        if notification_channel and 'notification_message_id' in queue:
            try:
                message = await notification_channel.fetch_message(queue['notification_message_id'])
                
                player_mentions = []
                for player in queue['players']:
                    player_mentions.append(f"<@{player['id']}>")
                
                players_list = '\n'.join(player_mentions) if player_mentions else "No players"
                
                embed = discord.Embed(
                    title="📢 GB Queue",
                    description=f"Queue for **{queue['day']} at {queue['time']}**",
                    color=0x00ff00
                )
                embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
                embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
                embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
                embed.add_field(name=f"Current Players ({len(queue['players'])}/{queue['max_players']})", 
                              value=players_list, 
                              inline=False)
                
                await message.edit(embed=embed)
                
                if player_info:
                    await notification_channel.send(
                        f"🎮 <@{player_info['id']}> {action} to the queue for **{queue['day']} at {queue['time']}**!"
                    )
                    
            except discord.NotFound:
                print(f"Notification message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating notification: {e}")
        
        if display_channel and 'display_message_id' in queue:
            try:
                display_message = await display_channel.fetch_message(queue['display_message_id'])
                
                player_display = []
                for i, player in enumerate(queue['players'], 1):
                    player_display.append(f"{i}. <@{player['id']}>")
                
                players_display_text = '\n'.join(player_display) if player_display else "The queue is empty"
                
                status = "🟢 Open" if len(queue['players']) < queue['max_players'] else "🔴 Full"
                color = 0x00ff00 if len(queue['players']) < queue['max_players'] else 0xff0000
                
                queue_embed = discord.Embed(
                    title=f"📅 {queue['day']} - {queue['time']}",
                    description=f"Queue ID: #{queue['id']}\n"
                              f"Status: {status}\n"
                              f"Players: {len(queue['players'])}/{queue['max_players']}",
                    color=color
                )
                
                queue_embed.add_field(
                    name="Players in queue:",
                    value=players_display_text,
                    inline=False
                )
                
                queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
                
                await display_message.edit(embed=queue_embed)
                
            except discord.NotFound:
                print(f"Display message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating display: {e}")

class gbFridayTimeSelectionView(View):
    def __init__(self, user_id=None):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392
        self.user_id = user_id
        self.setup_time_buttons()
    
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)

    async def get_display_channel(self):
        return bot.get_channel(self.display_channel_id)

    def setup_time_buttons(self):
        time_slots = [
            ("1PM EST", discord.ButtonStyle.primary),
            ("2PM EST", discord.ButtonStyle.primary),
            ("3PM EST", discord.ButtonStyle.primary),
            ("4PM EST", discord.ButtonStyle.primary),
            ("5PM EST", discord.ButtonStyle.primary),
            ("6PM EST", discord.ButtonStyle.primary),
        ]
        
        row = 0
        for i, (time_slot, style) in enumerate(time_slots):
            existing_queue = gb_queue_manager.get_queue_for_day_and_time("Friday", time_slot)
            
            if existing_queue:
                # Проверяем, присоединился ли уже пользователь к этой очереди
                is_user_in_queue = False
                if self.user_id:
                    is_user_in_queue = any(player['id'] == self.user_id for player in existing_queue['players'])
                
                if is_user_in_queue:
                    # Если пользователь уже в очереди - показываем кнопку для выхода
                    button = discord.ui.Button(
                        label=f"{time_slot} (Leave)",
                        style=discord.ButtonStyle.danger,
                        row=row,
                        emoji="❌"
                    )
                    button.callback = self.create_leave_callback(time_slot)
                    self.add_item(button)
                else:
                    # Если пользователь не в очереди - показываем кнопку для присоединения
                    button = discord.ui.Button(
                        label=f"{time_slot} ({len(existing_queue['players'])}/24)",
                        style=discord.ButtonStyle.success,
                        row=row,
                        emoji="➕"
                    )
                    button.callback = self.create_join_callback(time_slot)
                    self.add_item(button)
            
            if (i + 1) % 2 == 0:
                row += 1
    
    def create_join_callback(self, time_slot: str):
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Friday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            if any(player['id'] == interaction.user.id for player in queue['players']):
                await interaction.response.send_message(
                    "You are already in this queue!",
                    ephemeral=True
                )
                return
            
            if len(queue['players']) >= queue['max_players']:
                await interaction.response.send_message(
                    "The queue is full!",
                    ephemeral=True
                )
                return

            await interaction.response.defer(ephemeral=True, thinking=True)
            
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            gb_queue_manager.add_player_to_queue(queue['id'], player_info)
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            await self.update_queue_messages(updated_queue, player_info, "Joined")
            
            updated_view = gbFridayTimeSelectionView(user_id=interaction.user.id)
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"✅ You have joined the queue for Friday at {time_slot}!\n"
                f"Position: {len(updated_queue['players'])}/{updated_queue['max_players']}",
                ephemeral=True
            )
        
        return callback

    def create_leave_callback(self, time_slot: str):
        """Создаем callback для выхода из очереди"""
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Friday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            # Проверяем, присоединился ли пользователь к очереди
            player_in_queue = any(player['id'] == interaction.user.id for player in queue['players'])
            
            if not player_in_queue:
                await interaction.response.send_message(
                    "You are not in this queue!",
                    ephemeral=True
                )
                return
            
            # Сначала отвечаем
            await interaction.response.defer(ephemeral=True, thinking=True)
            
            # Удаляем игрока из очереди
            gb_queue_manager.remove_player_from_queue(queue['id'], interaction.user.id)
            
            # Получаем ОБНОВЛЕННУЮ очередь
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            # Получаем информацию об игроке для уведомления
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            # Обновляем сообщения с новым списком игроков
            await self.update_queue_messages(updated_queue, player_info, "Left")
            
            # Обновляем View, чтобы показать кнопку "Join" вместо "Leave"
            updated_view = gbFridayTimeSelectionView(user_id=interaction.user.id)
            
            # Пытаемся обновить сообщение с новым View
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"❌ You have left the queue for Friday at {time_slot}!",
                ephemeral=True
            )
        
        return callback
    
    async def update_queue_messages(self, queue: dict, player_info: dict, action: str):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()
        
        if notification_channel and 'notification_message_id' in queue:
            try:
                message = await notification_channel.fetch_message(queue['notification_message_id'])
                
                player_mentions = []
                for player in queue['players']:
                    player_mentions.append(f"<@{player['id']}>")
                
                players_list = '\n'.join(player_mentions) if player_mentions else "No players"
                
                embed = discord.Embed(
                    title="📢 GB Queue",
                    description=f"Queue for **{queue['day']} at {queue['time']}**",
                    color=0x00ff00
                )
                embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
                embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
                embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
                embed.add_field(name=f"Current Players ({len(queue['players'])}/{queue['max_players']})", 
                              value=players_list, 
                              inline=False)
                
                await message.edit(embed=embed)
                
                if player_info:
                    await notification_channel.send(
                        f"🎮 <@{player_info['id']}> {action} to the queue for **{queue['day']} at {queue['time']}**!"
                    )
                    
            except discord.NotFound:
                print(f"Notification message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating notification: {e}")
        
        if display_channel and 'display_message_id' in queue:
            try:
                display_message = await display_channel.fetch_message(queue['display_message_id'])
                
                player_display = []
                for i, player in enumerate(queue['players'], 1):
                    player_display.append(f"{i}. <@{player['id']}>")
                
                players_display_text = '\n'.join(player_display) if player_display else "The queue is empty"
                
                status = "🟢 Open" if len(queue['players']) < queue['max_players'] else "🔴 Full"
                color = 0x00ff00 if len(queue['players']) < queue['max_players'] else 0xff0000
                
                queue_embed = discord.Embed(
                    title=f"📅 {queue['day']} - {queue['time']}",
                    description=f"Queue ID: #{queue['id']}\n"
                              f"Status: {status}\n"
                              f"Players: {len(queue['players'])}/{queue['max_players']}",
                    color=color
                )
                
                queue_embed.add_field(
                    name="Players in queue:",
                    value=players_display_text,
                    inline=False
                )
                
                queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
                
                await display_message.edit(embed=queue_embed)
                
            except discord.NotFound:
                print(f"Display message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating display: {e}")

class gbSaturdayTimeSelectionView(View):
    def __init__(self, user_id=None):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392
        self.user_id=user_id
        self.setup_time_buttons()
    
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)

    async def get_display_channel(self):
        return bot.get_channel(self.display_channel_id)

    def setup_time_buttons(self):
        time_slots = [
            ("1PM EST", discord.ButtonStyle.primary),
            ("2PM EST", discord.ButtonStyle.primary),
            ("3PM EST", discord.ButtonStyle.primary),
            ("4PM EST", discord.ButtonStyle.primary),
            ("5PM EST", discord.ButtonStyle.primary),
            ("6PM EST", discord.ButtonStyle.primary),
        ]
        
        row = 0
        for i, (time_slot, style) in enumerate(time_slots):
            existing_queue = gb_queue_manager.get_queue_for_day_and_time("Saturday", time_slot)
            
            if existing_queue:
                # Проверяем, присоединился ли уже пользователь к этой очереди
                is_user_in_queue = False
                if self.user_id:
                    is_user_in_queue = any(player['id'] == self.user_id for player in existing_queue['players'])
                
                if is_user_in_queue:
                    # Если пользователь уже в очереди - показываем кнопку для выхода
                    button = discord.ui.Button(
                        label=f"{time_slot} (Leave)",
                        style=discord.ButtonStyle.danger,
                        row=row,
                        emoji="❌"
                    )
                    button.callback = self.create_leave_callback(time_slot)
                    self.add_item(button)
                else:
                    # Если пользователь не в очереди - показываем кнопку для присоединения
                    button = discord.ui.Button(
                        label=f"{time_slot} ({len(existing_queue['players'])}/24)",
                        style=discord.ButtonStyle.success,
                        row=row,
                        emoji="➕"
                    )
                    button.callback = self.create_join_callback(time_slot)
                    self.add_item(button)
            
            if (i + 1) % 2 == 0:
                row += 1
    
    def create_join_callback(self, time_slot: str):
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Saturday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            if any(player['id'] == interaction.user.id for player in queue['players']):
                await interaction.response.send_message(
                    "You are already in this queue!",
                    ephemeral=True
                )
                return
            
            if len(queue['players']) >= queue['max_players']:
                await interaction.response.send_message(
                    "The queue is full!",
                    ephemeral=True
                )
                return

            await interaction.response.defer(ephemeral=True, thinking=True)
            
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            gb_queue_manager.add_player_to_queue(queue['id'], player_info)
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            await self.update_queue_messages(updated_queue, player_info, "Joined")
            
            updated_view = gbSaturdayTimeSelectionView(user_id=interaction.user.id)
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"✅ You have joined the queue for Saturday at {time_slot}!\n"
                f"Position: {len(updated_queue['players'])}/{updated_queue['max_players']}",
                ephemeral=True
            )
        
        return callback

    def create_leave_callback(self, time_slot: str):
        """Создаем callback для выхода из очереди"""
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Saturday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            # Проверяем, присоединился ли пользователь к очереди
            player_in_queue = any(player['id'] == interaction.user.id for player in queue['players'])
            
            if not player_in_queue:
                await interaction.response.send_message(
                    "You are not in this queue!",
                    ephemeral=True
                )
                return
            
            # Сначала отвечаем
            await interaction.response.defer(ephemeral=True, thinking=True)
            
            # Удаляем игрока из очереди
            gb_queue_manager.remove_player_from_queue(queue['id'], interaction.user.id)
            
            # Получаем ОБНОВЛЕННУЮ очередь
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            # Получаем информацию об игроке для уведомления
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            # Обновляем сообщения с новым списком игроков
            await self.update_queue_messages(updated_queue, player_info, "Left")
            
            # Обновляем View, чтобы показать кнопку "Join" вместо "Leave"
            updated_view = gbSaturdayTimeSelectionView(user_id=interaction.user.id)
            
            # Пытаемся обновить сообщение с новым View
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"❌ You have left the queue for Saturday at {time_slot}!",
                ephemeral=True
            )
        
        return callback
    
    async def update_queue_messages(self, queue: dict, player_info: dict, action: str):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()
        
        if notification_channel and 'notification_message_id' in queue:
            try:
                message = await notification_channel.fetch_message(queue['notification_message_id'])
                
                player_mentions = []
                for player in queue['players']:
                    player_mentions.append(f"<@{player['id']}>")
                
                players_list = '\n'.join(player_mentions) if player_mentions else "No players"
                
                embed = discord.Embed(
                    title="📢 GB Queue",
                    description=f"Queue for **{queue['day']} at {queue['time']}**",
                    color=0x00ff00
                )
                embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
                embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
                embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
                embed.add_field(name=f"Current Players ({len(queue['players'])}/{queue['max_players']})", 
                              value=players_list, 
                              inline=False)
                
                await message.edit(embed=embed)
                
                if player_info:
                    await notification_channel.send(
                        f"🎮 <@{player_info['id']}> {action} to the queue for **{queue['day']} at {queue['time']}**!"
                    )
                    
            except discord.NotFound:
                print(f"Notification message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating notification: {e}")
        
        if display_channel and 'display_message_id' in queue:
            try:
                display_message = await display_channel.fetch_message(queue['display_message_id'])
                
                player_display = []
                for i, player in enumerate(queue['players'], 1):
                    player_display.append(f"{i}. <@{player['id']}>")
                
                players_display_text = '\n'.join(player_display) if player_display else "The queue is empty"
                
                status = "🟢 Open" if len(queue['players']) < queue['max_players'] else "🔴 Full"
                color = 0x00ff00 if len(queue['players']) < queue['max_players'] else 0xff0000
                
                queue_embed = discord.Embed(
                    title=f"📅 {queue['day']} - {queue['time']}",
                    description=f"Queue ID: #{queue['id']}\n"
                              f"Status: {status}\n"
                              f"Players: {len(queue['players'])}/{queue['max_players']}",
                    color=color
                )
                
                queue_embed.add_field(
                    name="Players in queue:",
                    value=players_display_text,
                    inline=False
                )
                
                queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
                
                await display_message.edit(embed=queue_embed)
                
            except discord.NotFound:
                print(f"Display message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating display: {e}")

class gbSundayTimeSelectionView(View):
    def __init__(self, user_id=None):
        super().__init__(timeout=180)
        self.notification_channel_id = 1446504647694221392
        self.display_channel_id = 1446504647694221392
        self.user_id=user_id
        self.setup_time_buttons()
    
    async def get_notification_channel(self):
        return bot.get_channel(self.notification_channel_id)

    async def get_display_channel(self):
        return bot.get_channel(self.display_channel_id)

    def setup_time_buttons(self):
        time_slots = [
            ("1PM EST", discord.ButtonStyle.primary),
            ("2PM EST", discord.ButtonStyle.primary),
            ("3PM EST", discord.ButtonStyle.primary),
            ("4PM EST", discord.ButtonStyle.primary),
            ("5PM EST", discord.ButtonStyle.primary),
            ("6PM EST", discord.ButtonStyle.primary),
        ]
        
        row = 0
        for i, (time_slot, style) in enumerate(time_slots):
            existing_queue = gb_queue_manager.get_queue_for_day_and_time("Sunday", time_slot)
            
            if existing_queue:
                # Проверяем, присоединился ли уже пользователь к этой очереди
                is_user_in_queue = False
                if self.user_id:
                    is_user_in_queue = any(player['id'] == self.user_id for player in existing_queue['players'])
                
                if is_user_in_queue:
                    # Если пользователь уже в очереди - показываем кнопку для выхода
                    button = discord.ui.Button(
                        label=f"{time_slot} (Leave)",
                        style=discord.ButtonStyle.danger,
                        row=row,
                        emoji="❌"
                    )
                    button.callback = self.create_leave_callback(time_slot)
                    self.add_item(button)
                else:
                    # Если пользователь не в очереди - показываем кнопку для присоединения
                    button = discord.ui.Button(
                        label=f"{time_slot} ({len(existing_queue['players'])}/24)",
                        style=discord.ButtonStyle.success,
                        row=row,
                        emoji="➕"
                    )
                    button.callback = self.create_join_callback(time_slot)
                    self.add_item(button)
            
            if (i + 1) % 2 == 0:
                row += 1
    
    def create_join_callback(self, time_slot: str):
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Sunday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            if any(player['id'] == interaction.user.id for player in queue['players']):
                await interaction.response.send_message(
                    "You are already in this queue!",
                    ephemeral=True
                )
                return
            
            if len(queue['players']) >= queue['max_players']:
                await interaction.response.send_message(
                    "The queue is full!",
                    ephemeral=True
                )
                return

            await interaction.response.defer(ephemeral=True, thinking=True)
            
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            gb_queue_manager.add_player_to_queue(queue['id'], player_info)
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            await self.update_queue_messages(updated_queue, player_info, "Joined")
            
            updated_view = gbSundayTimeSelectionView(user_id=interaction.user.id)
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"✅ You have joined the queue for Sunday at {time_slot}!\n"
                f"Position: {len(updated_queue['players'])}/{updated_queue['max_players']}",
                ephemeral=True
            )
        
        return callback

    def create_leave_callback(self, time_slot: str):
        """Создаем callback для выхода из очереди"""
        async def callback(interaction: discord.Interaction):
            queue = gb_queue_manager.get_queue_for_day_and_time("Sunday", time_slot)
            
            if not queue:
                await interaction.response.send_message(
                    "Queue not found!",
                    ephemeral=True
                )
                return
            
            # Проверяем, присоединился ли пользователь к очереди
            player_in_queue = any(player['id'] == interaction.user.id for player in queue['players'])
            
            if not player_in_queue:
                await interaction.response.send_message(
                    "You are not in this queue!",
                    ephemeral=True
                )
                return
            
            # Сначала отвечаем
            await interaction.response.defer(ephemeral=True, thinking=True)
            
            # Удаляем игрока из очереди
            gb_queue_manager.remove_player_from_queue(queue['id'], interaction.user.id)
            
            # Получаем ОБНОВЛЕННУЮ очередь
            updated_queue = gb_queue_manager.get_queue_by_id(queue['id'])
            
            # Получаем информацию об игроке для уведомления
            player_info = {
                'id': interaction.user.id,
                'name': interaction.user.name,
                'mention': interaction.user.mention
            }
            
            # Обновляем сообщения с новым списком игроков
            await self.update_queue_messages(updated_queue, player_info, "Left")
            
            # Обновляем View, чтобы показать кнопку "Join" вместо "Leave"
            updated_view = gbSundayTimeSelectionView(user_id=interaction.user.id)
            
            # Пытаемся обновить сообщение с новым View
            try:
                original_message = await interaction.original_response()
                await original_message.edit(view=updated_view)
            except Exception as e:
                print(f"Error updating view: {e}")
            
            await interaction.followup.send(
                f"❌ You have left the queue for Sunday at {time_slot}!",
                ephemeral=True
            )
        
        return callback
    
    async def update_queue_messages(self, queue: dict, player_info: dict, action: str):
        notification_channel = await self.get_notification_channel()
        display_channel = await self.get_display_channel()
        
        if notification_channel and 'notification_message_id' in queue:
            try:
                message = await notification_channel.fetch_message(queue['notification_message_id'])
                
                player_mentions = []
                for player in queue['players']:
                    player_mentions.append(f"<@{player['id']}>")
                
                players_list = '\n'.join(player_mentions) if player_mentions else "No players"
                
                embed = discord.Embed(
                    title="📢 GB Queue",
                    description=f"Queue for **{queue['day']} at {queue['time']}**",
                    color=0x00ff00
                )
                embed.add_field(name="Queue ID", value=f"#{queue['id']}", inline=True)
                embed.add_field(name="Max Players", value=str(queue['max_players']), inline=True)
                embed.add_field(name="Created By", value=queue['created_by']['mention'], inline=True)
                embed.add_field(name=f"Current Players ({len(queue['players'])}/{queue['max_players']})", 
                              value=players_list, 
                              inline=False)
                
                await message.edit(embed=embed)
                
                if player_info:
                    await notification_channel.send(
                        f"🎮 <@{player_info['id']}> {action} to the queue for **{queue['day']} at {queue['time']}**!"
                    )
                    
            except discord.NotFound:
                print(f"Notification message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating notification: {e}")
        
        if display_channel and 'display_message_id' in queue:
            try:
                display_message = await display_channel.fetch_message(queue['display_message_id'])
                
                player_display = []
                for i, player in enumerate(queue['players'], 1):
                    player_display.append(f"{i}. <@{player['id']}>")
                
                players_display_text = '\n'.join(player_display) if player_display else "The queue is empty"
                
                status = "🟢 Open" if len(queue['players']) < queue['max_players'] else "🔴 Full"
                color = 0x00ff00 if len(queue['players']) < queue['max_players'] else 0xff0000
                
                queue_embed = discord.Embed(
                    title=f"📅 {queue['day']} - {queue['time']}",
                    description=f"Queue ID: #{queue['id']}\n"
                              f"Status: {status}\n"
                              f"Players: {len(queue['players'])}/{queue['max_players']}",
                    color=color
                )
                
                queue_embed.add_field(
                    name="Players in queue:",
                    value=players_display_text,
                    inline=False
                )
                
                queue_embed.set_footer(text=f"Created by: {queue['created_by']['name']}")
                
                await display_message.edit(embed=queue_embed)
                
            except discord.NotFound:
                print(f"Display message not found for queue #{queue['id']}")
            except Exception as e:
                print(f"Error updating display: {e}")






@bot.command(name='menu')
async def menu_command(ctx):
    # ID разрешенного канала
    ALLOWED_CHANNEL_ID = 1446504325047255183 #private play
    
    # Проверяем, в правильном ли канале команда
    if ctx.channel.id != ALLOWED_CHANNEL_ID:
        # Можно отправить сообщение об ошибке или просто игнорировать
        error_msg = await ctx.send(f"❌ This command only works in <#{ALLOWED_CHANNEL_ID}>")
        return
    
    embed = discord.Embed(
        title="📋 Bot's main menu",
        description="Please select the desired option using the buttons below:",
        color=0x0099ff
    )
    embed.set_footer(text="The bot is ready to work!")
    
    view = MenuView()
    await ctx.send(embed=embed, view=view)

# Событие при запуске бота
@bot.event
async def on_ready():
    print(f'Бот {bot.user.name} успешно запущен!')
    print(f'ID бота: {bot.user.id}')
    print(f'Количестatо серatероat: {len(bot.guilds)}')
    
    # Устанаatлиatаем статус бота
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="GW2"
        )
    )

# Запуск бота
if __name__ == "__main__":
    bot.run('MTQ0NjQ5OTc1MDIyMzU0ODQ0Ng.GWfo1w.ez3wypS1mzya2uz82-aQvH6vhqNQZSHMA7QqM4')
