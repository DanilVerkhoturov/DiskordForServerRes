import discord
from discord.ext import commands
from discord.ui import Modal, TextInput, View, Select, Button

TOKEN = 'MTM5MjQ4Nzc4MDEwOTUyMDkxNg.GeBTe9._QbVAu4Rj_QmfI3ebgamVve2Bu5Ynh-8wG5F-o'
APPLICATION_CHANNEL_ID = 1392448404575223940
BUTTON_CHANNEL_ID = 1392416085839708293 
ROLE_ID_TO_GIVE = 1392408121347149834

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True
bot = commands.Bot(command_prefix="/", intents=intents)

class ApplicationModal(Modal, title="Заявка на роль"):
    def __init__(self, server_name: str):
        super().__init__()
        self.server_name = server_name

        self.static1_input = TextInput(
            label="#Static 1 персонажа",
            placeholder="#123456789",
            required=True,
            max_length=100
        )
        self.static2_input = TextInput(
            label="#Static 2 персонажа",
            placeholder="Если нет, оставьте пустым",
            required=False,
            max_length=100
        )
        self.static3_input = TextInput(
            label="#Static 3 персонажа",
            placeholder="Если нет, оставьте пустым",
            required=False,
            max_length=100
        )
        self.screens_input = TextInput(
            label="Ссылки на скриншоты (imgur, yapx)",
            placeholder="1. Планшет: <ссылка>\n2. Меню выбора: <ссылка>",
            style=discord.TextStyle.paragraph,
            required=True,
            max_length=500
        )

        self.add_item(self.static1_input)
        self.add_item(self.static2_input)
        self.add_item(self.static3_input)
        self.add_item(self.screens_input)

    async def on_submit(self, interaction: discord.Interaction):
        user = interaction.user

        application_channel = bot.get_channel(APPLICATION_CHANNEL_ID)
        if application_channel is None:
            print("Канал для заявок не найден.")
            await interaction.response.send_message("Ошибка: канал для заявок не найден.", ephemeral=True)
            return

        embed = discord.Embed(title="Новая заявка на роль", color=discord.Color.green())
        embed.add_field(name="Пользователь", value=user.mention, inline=False)
        embed.add_field(name="ID", value=str(user.id), inline=False)
        embed.add_field(name="Сервер", value=self.server_name, inline=False)
        embed.add_field(name="#Static 1", value=self.static1_input.value, inline=False)
        if self.static2_input.value:
            embed.add_field(name="#Static 2", value=self.static2_input.value, inline=False)
        if self.static3_input.value:
            embed.add_field(name="#Static 3", value=self.static3_input.value, inline=False)
        embed.add_field(name="Скриншоты", value=self.screens_input.value, inline=False)
        embed.set_thumbnail(url=user.avatar.url if user.avatar else None)

        view = ApplicationApprovalView(user)

        await application_channel.send(embed=embed, view=view)
        await interaction.response.send_message("✅ Ваша заявка отправлена!", ephemeral=True)

class ServerSelect(discord.ui.Select):
    def __init__(self):
        options = [
            #discord.SelectOption(label="🗽 New-York", description="Первый сервер"),
            #discord.SelectOption(label="🚗 Detroit", description="Второй сервер"),
            #discord.SelectOption(label="🏙️ Chicago", description="Третий сервер"),
            #discord.SelectOption(label="🌉 San-Francisco", description="Четвёртый сервер"),
            #discord.SelectOption(label="🍑 Atlanta", description="Пятый сервер"),
            #discord.SelectOption(label="🌴 San-Diego", description="Шестой сервер"),
            #discord.SelectOption(label="🌇 Los-Angeles", description="Седьмой сервер"),
            #discord.SelectOption(label="🌴 Miami", description="Восьмой сервер"),
            #discord.SelectOption(label="🎰 Las-Vegas", description="Девятый сервер"),
            #discord.SelectOption(label="🏛️ Washington", description="Десятый сервер"),
            #discord.SelectOption(label="🤠 Dallas", description="Одинадцатый сервер"),
            #discord.SelectOption(label="🎓 Boston", description="Двенадцатый сервер"),
            #discord.SelectOption(label="⛽ Houston", description="Тринадцатый сервер"),
            #discord.SelectOption(label="🌧️ Seattle", description="Четырнадцатый сервер"),
            discord.SelectOption(label="🌵 Phoenix", description="Пятнадцатый сервер"),
        ]
        super().__init__(placeholder="Выберите сервер...", min_values=1, max_values=1, options=options)

    async def callback(self, interaction: discord.Interaction):
        selected_server = self.values[0]
        await interaction.response.send_modal(ApplicationModal(server_name=selected_server))

class ServerSelectView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ServerSelect())

class RejectReasonModal(Modal, title="Причина отклонения заявки"):
    def __init__(self, view: View, moderator: discord.Member, applicant: discord.User):
        super().__init__()
        self.view = view
        self.moderator = moderator
        self.applicant = applicant

        self.reason_input = TextInput(
            label="Причина отклонения",
            placeholder="Например: недостаточно скриншотов или неверные данные",
            style=discord.TextStyle.paragraph,
            required=True,
            max_length=300
        )
        self.add_item(self.reason_input)

    async def on_submit(self, interaction: discord.Interaction):
        for child in self.view.children:
            child.disabled = True
        await interaction.message.edit(view=self.view)

        await interaction.response.send_message(
            f"❌ Заявка пользователя {self.applicant.mention} отклонена.\nПричина: {self.reason_input.value}",
            ephemeral=True
        )

        try:
            await self.applicant.send(
                f"😔 Ваша заявка была отклонена модератором {self.moderator.mention}.\nПричина: {self.reason_input.value}"
            )
        except discord.Forbidden:
            print(f"⚠️ Не удалось отправить ЛС {self.applicant}. Возможно, у него закрыты сообщения.")


class ApplicationApprovalView(View):
    def __init__(self, applicant: discord.User):
        super().__init__(timeout=None)
        self.applicant = applicant

    @discord.ui.button(label="Одобрить", style=discord.ButtonStyle.success)
    async def approve(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        member = guild.get_member(self.applicant.id)
        if member is None:
            await interaction.response.send_message("❌ Пользователь не найден на сервере.", ephemeral=True)
            return

        role = guild.get_role(ROLE_ID_TO_GIVE)
        if role is None:
            await interaction.response.send_message("❌ Роль для выдачи не найдена.", ephemeral=True)
            return

        try:
            await member.add_roles(role, reason="Заявка одобрена модератором")

            for child in self.children:
                child.disabled = True
            await interaction.message.edit(view=self)

            await interaction.response.send_message(f"✅ Роль выдана пользователю {member.mention}", ephemeral=True)

            try:
                await member.send("🎉 Ваша заявка одобрена! Вам была выдана роль Рыбак.")
            except discord.Forbidden:
                print(f"⚠️ Не удалось отправить ЛС {member}. Возможно, у него закрыты сообщения.")
        except Exception as e:
            await interaction.response.send_message(f"Ошибка при выдаче роли: {e}", ephemeral=True)

    @discord.ui.button(label="Отклонить", style=discord.ButtonStyle.danger)
    async def reject(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_modal(RejectReasonModal(view=self, moderator=interaction.user, applicant=self.applicant))

@bot.tree.command(name="setup_button", description="Установить кнопку для заявок")
async def setup_button(interaction: discord.Interaction):
    channel = bot.get_channel(BUTTON_CHANNEL_ID)
    if channel is None:
        await interaction.response.send_message("❌ Не найден канал для установки кнопки.", ephemeral=True)
        return

    embed = discord.Embed(
        title="🎣 Рыбаки Majestic RP",
        description=(
            "Мы рады приветствовать тебя в уникальном комьюнити рыбаков на серверах **Majestic**!\n\n"
            "Чтобы получить доступ к каналам с **секретными крючками**, **полезными фишками** и **закрытым чатом**, "
            "заполни форму ниже по кнопке **Подать заявку**"
            "Примеры скриншотов показаны выше, после отправки заявки ожидайте проверки и подтверждения!"

        ),
        color=discord.Color.blue()
    )

    view = discord.ui.View(timeout=None)
    view.add_item(discord.ui.Button(label="Подать заявку", custom_id="apply_button", style=discord.ButtonStyle.primary))

    await channel.send(embed=embed, view=view)
    await interaction.response.send_message("✅ Кнопка установлена!", ephemeral=True)

@bot.event
async def on_interaction(interaction: discord.Interaction):
    if interaction.type == discord.InteractionType.component and interaction.data.get("custom_id") == "apply_button":
        await interaction.response.send_message("Выберите сервер для заявки:", view=ServerSelectView(), ephemeral=True)

@bot.event
async def on_ready():
    print(f'Бот {bot.user} запущен!')
    try:
        synced = await bot.tree.sync()
        print(f"Синхронизировано {len(synced)} команд")
    except Exception as e:
        print(f"Ошибка синхронизации команд: {e}")

bot.run(TOKEN)
