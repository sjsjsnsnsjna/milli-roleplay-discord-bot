import asyncio
import discord
from discord.ext import commands

# 1. ÖNCE BOT NESNESİNİ TANIMLAYIN
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# 2. SONRA KOMUTLARI EKLEYİN

# ==============================================================================
#                 TICKET VE ÇETE BASKIN SİSTEMLERİ (BİRLEŞİK SÜRÜM)
# ==============================================================================

# --- 1. MENÜLÜ TICKET SİSTEMİ BİLEŞENLERİ ---

class TicketDropdown(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Başvurular", description="Yetkili, iş ortaklığı veya diğer başvurular.", emoji="📝", value="basvuru"),
            discord.SelectOption(label="Şikayetler", description="Üye şikayetleri veya sunucu sorunları.", emoji="⚠️", value="sikayet")
        ]
        super().__init__(placeholder="Açmak istediğiniz destek türünü seçin...", min_values=1, max_values=1, options=options, custom_id="ticket_secim_menusu")

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        kullanici = interaction.user
        secim = self.values
        
        kanal_oneki = "başvuru" if secim == "basvuru" else "şikayet"
        tur_adi = "Başvuru Talebi" if secim == "basvuru" else "Şikayet Talebi"
        
        DESTEK_ROL_ID = 1519756783055405076
        destek_rolu = guild.get_role(DESTEK_ROL_ID)
        
        mevcut_kanal = discord.utils.get(guild.text_channels, name=f"{kanal_oneki}-{kullanici.name.lower()}")
        if mevcut_kanal:
            await interaction.response.send_message(f"Zaten açık bir `{tur_adi}` kanalınız var: {mevcut_kanal.mention}", ephemeral=True)
            return

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            kullanici: discord.PermissionOverwrite(read_messages=True, send_messages=True, embed_links=True, attach_files=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }
        if destek_rolu:
            overwrites[destek_rolu] = discord.PermissionOverwrite(read_messages=True, send_messages=True, embed_links=True, attach_files=True)

        ticket_kanali = await guild.create_text_channel(name=f"{kanal_oneki}-{kullanici.name}", overwrites=overwrites)
        await interaction.response.send_message(f"`{tur_adi}` kanalınız başarıyla oluşturuldu! {ticket_kanali.mention}", ephemeral=True)

        embed = discord.Embed(
            title=f"🎫 {tur_adi}",
            description=f"Merhaba {kullanici.mention}, başarıyla bir **{tur_adi}** oluşturdunuz.\nDestek ekibimiz en kısa sürede sizinle ilgilenecektir.\n\nİşiniz bittiğinde aşağıdaki kırmızı butona tıklayarak kanalı kapatabilirsiniz.",
            color=discord.Color.blue() if secim == "basvuru" else discord.Color.red()
        )
        rol_etiketi = destek_rolu.mention if destek_rolu else f"<@&{DESTEK_ROL_ID}>"
        await ticket_kanali.send(content=rol_etiketi, embed=embed, view=OrtakKapatView())


class TicketPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketDropdown())


# --- 2. ÇETE BASKIN SİSTEMİ BİLEŞENLERİ ---

class CeteBaskinView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    async def baskin_kanali_ac(self, interaction: discord.Interaction, baskin_turu: str, kanal_oneki: str):
        guild = interaction.guild
        kullanici = interaction.user
        
        DESTEK_ROL_ID = 1519756783055405076
        destek_rolu = guild.get_role(DESTEK_ROL_ID)
        
        mevcut_kanal = discord.utils.get(guild.text_channels, name=f"{kanal_oneki}-{kullanici.name.lower()}")
        if mevcut_kanal:
            await interaction.response.send_message(f"Zaten açık bir `{baskin_turu}` talebiniz var: {mevcut_kanal.mention}", ephemeral=True)
            return

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            kullanici: discord.PermissionOverwrite(read_messages=True, send_messages=True, embed_links=True, attach_files=True),
            guild.me: discord.PermissionOverwrite(read_messages=True, send_messages=True)
        }
        if destek_rolu:
            overwrites[destek_rolu] = discord.PermissionOverwrite(read_messages=True, send_messages=True, embed_links=True, attach_files=True)

        baskin_kanali = await guild.create_text_channel(name=f"{kanal_oneki}-{kullanici.name}", overwrites=overwrites)
        await interaction.response.send_message(f"`{baskin_turu}` başvuru kanalınız oluşturuldu! {baskin_kanali.mention}", ephemeral=True)

        embed = discord.Embed(
            title=f"⚔️ {baskin_turu} Başvurusu",
            description=f"Merhaba {kullanici.mention}, açtığınız bu kanal üzerinden yetkililere baskın planınızı, katılacak kişi sayısını ve senaryonuzu iletiniz.\n\nİşlem bittiğinde aşağıdaki butondan kanalı kapatabilirsiniz.",
            color=discord.Color.blue()
        )
        rol_etiketi = destek_rolu.mention if destek_rolu else f"<@&{DESTEK_ROL_ID}>"
        await baskin_kanali.send(content=rol_etiketi, embed=embed, view=OrtakKapatView())

    @discord.ui.button(label="PD Baskını", style=discord.ButtonStyle.blurple, custom_id="pd_baskini_butonu", emoji="🚓")
    async def pd_baskini(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.baskin_kanali_ac(interaction, "PD Baskını", "pd-baskın")

    @discord.ui.button(label="Hood Baskını", style=discord.ButtonStyle.success, custom_id="hood_baskini_butonu", emoji="🏡")
    async def hood_baskini(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.baskin_kanali_ac(interaction, "Hood Baskını", "hood-baskın")

    @discord.ui.button(label="Mekan Baskını", style=discord.ButtonStyle.danger, custom_id="mekan_baskini_butonu", emoji="🏭")
    async def mekan_baskini(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.baskin_kanali_ac(interaction, "Mekan Baskını", "mekan-baskın")


# --- 3. GÜVENLİ ORTAK KAPATMA BUTONU (404 HATASINI ENGELLER) ---

class OrtakKapatView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Kanalı Kapat", style=discord.ButtonStyle.red, custom_id="ortak_kapatma_butonu", emoji="🔒")
    async def kanali_kapat(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Bu kanal 3 saniye içinde siliniyor...", ephemeral=False)
        await asyncio.sleep(3)
        try:
            await interaction.channel.delete()
        except discord.NotFound:
            pass


# --- 4. BOT AÇILDIĞINDA BUTONLARI VE MENÜLERİ AKTİF TUTMA ---

@bot.event
async def on_ready():
    # Bot yeniden başlatılsa bile eski panellerdeki butonların çalışmasını sağlar
    bot.add_view(TicketPanelView())
    bot.add_view(CeteBaskinView())
    bot.add_view(OrtakKapatView())
    print(f'{bot.user} olarak giriş yapıldı. Tüm sistemler başarıyla senkronize edildi!')


# --- 5. PANEL KURULUM KOMUTLARI ---

@bot.command()
@commands.has_permissions(administrator=True)
async def ticket(ctx):
    embed = discord.Embed(
        title="📩 Destek ve İletişim Paneli",
        description="Bizimle iletişime geçmek için lütfen aşağıdaki açılır menüden ilgili kategoriyi seçerek bir **Ticket** oluşturun.",
        color=discord.Color.green()
    )
    embed.set_footer(text="Gereksiz yere ticket açmak yaptırımlara sebep olabilir.")
    await ctx.send(embed=embed, view=TicketPanelView())


@bot.command()
@commands.has_permissions(administrator=True)
async def çete(ctx):
    embed = discord.Embed(
        title="🇹🇷 Milli Roleplay | Baskın Başvuruları",
        description=(
            "Aşağıdaki butonlardan baskın türünü seçerek başvurunuzu yapın. Yetkililer en kısa sürede inceleyip onay verecektir.\n\n"
            "**Kurallar:**\n"
            "• Her baskın öncesi rol yapış (RP) sebebi zorunludur.\n"
            "• Baskın Saatlerini bizlere iletin ona göre onay verelim.\n"
            "• Aynı hedefe günde yalnızca **1** baskın yapılabilir.\n"
            "• Yetkililer baskını izleme ve durdurma hakkına sahiptir.\n\n"
            "---\n\n"
            "🏛️ **Polis Departmanı Baskını**\n"
            "• Sadece çeteler veya mafyalar tarafından yapılabilir.\n"
            "• En az **4 kişi** gereklidir.\n"
            "• Senaryo ve hedef oda belirtilmelidir.\n\n"
            "🏡 **Hood Baskını**\n"
            "• Mahalle / sokak çeteleri arasında geçer.\n"
            "• En az **3 kişi** gereklidir.\n"
            "• Hedef ev veya çete merkezi olabilir.\n\n"
            "🏭 **Mekan Baskını**\n"
            "• İş yeri, bar, gece kulübü, depo vb.\n"
            "• En az **2 kişi** gereklidir.\n"
            "• Mekan sahibinin RP'de bulunması beklenir.\n\n"
            "⚠️ Başvuru yapabilmeniz için sunucumuzda en az **3 gün** kayıtlı olmanız gereklidir."
        ),
        color=discord.Color.blue()
    )
    embed.set_footer(text="Milli Roleplay | Baskın Sistemi")
    await ctx.send(embed=embed, view=CeteBaskinView())

from datetime import datetime, timedelta
import re

# Kullanıcıların mesaj geçmişini takip etmek için hafıza
# Yapısı: {kullanici_id: {"son_mesaj": str, "tekrar": int, "zamanlar": [datetime, ...]}}
kullanici_hafizasi = {}

@bot.event
async def on_message(message):
    # Botun kendi mesajlarını ve DM mesajlarını görmezden gel
    if message.author.bot or message.guild is None:
        return

    # Eğer mesajı atan kişi Yönetici ise filtreleri atla
    if message.author.guild_permissions.administrator:
        await bot.process_commands(message)
        return

    kullanici_id = message.author.id
    icerik = message.content.strip()
    su_an = datetime.now()

    # Kullanıcı hafızada yoksa ilk defa tanımla
    if kullanici_id not in kullanici_hafizasi:
        kullanici_hafizasi[kullanici_id] = {"son_mesaj": icerik, "tekrar": 1, "zamanlar": [su_an]}
    else:
        # --- FLOOD KONTROLÜ (5 Saniyede 5 Mesaj) ---
        kullanici_hafizasi[kullanici_id]["zamanlar"].append(su_an)
        
        # Son 5 saniye dışındaki eski mesaj zaman kayıtlarını temizle
        kullanici_hafizasi[kullanici_id]["zamanlar"] = [
            t for t in kullanici_hafizasi[kullanici_id]["zamanlar"] 
            if su_an - t < timedelta(seconds=5)
        ]

        # Eğer son 5 saniye içinde atılan mesaj sayısı 5 veya daha fazlaysa
        if len(kullanici_hafizasi[kullanici_id]["zamanlar"]) >= 5:
            kullanici_hafizasi[kullanici_id]["zamanlar"] = [] # Sayacı sıfırla
            try:
                await message.author.timeout(timedelta(minutes=2), reason="Hızlı mesaj göndermek (Flood)")
                await message.channel.send(f"⚠️ {message.author.mention}, çok hızlı mesaj gönderdiğin (Flood) için **2 dakika** susturuldun!")
                return
            except discord.Forbidden:
                print(f"Yetki Hatası: Flood yapan {message.author.name} susturulamadı.")

        # --- ARD ARDA AYNI MESAJI ATMA KONTROLÜ (Spam) ---
        son_icerik = kullanici_hafizasi[kullanici_id]["son_mesaj"]
        if icerik == son_icerik:
            kullanici_hafizasi[kullanici_id]["tekrar"] += 1
        else:
            kullanici_hafizasi[kullanici_id]["son_mesaj"] = icerik
            kullanici_hafizasi[kullanici_id]["tekrar"] = 1

        if kullanici_hafizasi[kullanici_id]["tekrar"] >= 3:
            kullanici_hafizasi[kullanici_id]["tekrar"] = 1 # Sayacı sıfırla
            try:
                await message.author.timeout(timedelta(minutes=10), reason="Ard arda 3 kez aynı mesajı atmak (Spam)")
                await message.channel.send(f"⚠️ {message.author.mention}, ard arda aynı mesajı 3 kez gönderdiğin için **10 dakika** susturuldun!")
                return
            except discord.Forbidden:
                print(f"Yetki Hatası: Spam yapan {message.author.name} susturulamadı.")

    # --- LİNK ENGELLEME KONTROLÜ ---
    link_regex = r"(https?:\/\/[^\s]+)|(www\.[^\s]+)"
    if re.search(link_regex, icerik):
        try:
            await message.delete() # Linki sil
            await message.author.timeout(timedelta(minutes=5), reason="Normal üye olarak link paylaşımı yapmak")
            await message.channel.send(f"🚫 {message.author.mention}, bu sunucuda link paylaşmak yasaktır! **5 dakika** susturuldun.", delete_after=10)
            return
        except discord.Forbidden:
            print(f"Yetki Hatası: Link atan {message.author.name} susturulamadı.")

    # Botun normal komutlarının (!ticket vb.) çalışmaya devam etmesi için gerekli satır
    await bot.process_commands(message)

import asyncio
import discord

LOG_KANAL_ID = 1505207942222188645

# --- 1. ROL DEĞİŞİKLİKLERİ LOGU (KİM KİME HANGİ ROLÜ VERDİ / ALDI) ---
@bot.event
async def on_member_update(before, after):
    # Sadece rol değişikliklerini kontrol et
    if before.roles == after.roles:
        return

    log_kanali = bot.get_channel(LOG_KANAL_ID)
    if not log_kanali:
        return

    # İşlemi yapan yetkiliyi bulmak için Denetim Kaydını (Audit Log) sorgula
    ekleyen_yetkili = "Bilinmiyor"
    await asyncio.sleep(1) # Discord API'nin logu işlemesi için kısa bir bekleme
    async for entry in after.guild.audit_logs(limit=1, action=discord.AuditLogAction.member_role_update):
        if entry.target.id == after.id:
            ekleyen_yetkili = entry.user.mention
            break

    embed = discord.Embed(title="🛡️ Rol Güncellemesi", color=discord.Color.blue(), timestamp=discord.utils.utcnow())
    embed.add_field(name="İşlem Yapılan Üye", value=f"{after.mention} (`{after.id}`)", inline=False)
    embed.add_field(name="İşlemi Yapan Yetkili", value=ekleyen_yetkili, inline=False)

    # Verilen Rolleri Bul
    verilen_roller = [role for role in after.roles if role not in before.roles]
    if verilen_roller:
        roller_str = ", ".join([r.mention for r in verilen_roller])
        embed.add_field(name="🟢 Verilen Rol(ler)", value=roller_str, inline=False)

    # Alınan Rolleri Bul
    alinan_roller = [role for role in before.roles if role not in after.roles]
    if alinan_roller:
        roller_str = ", ".join([r.mention for r in alinan_roller])
        embed.add_field(name="🔴 Alınan Rol(ler)", value=roller_str, inline=False)

    await log_kanali.send(embed=embed)


# --- 2. KANAL OLUŞTURMA LOGU (KİM AÇTI) ---
@bot.event
async def on_guild_channel_create(channel):
    log_kanali = bot.get_channel(LOG_KANAL_ID)
    if not log_kanali:
        return

    # Kanalı açan kişiyi bul
    acan_yetkili = "Bilinmiyor"
    await asyncio.sleep(1)
    async for entry in channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_create):
        if entry.target.id == channel.id:
            acan_yetkili = entry.user.mention
            break

    embed = discord.Embed(title="➕ Yeni Kanal Oluşturuldu", color=discord.Color.green(), timestamp=discord.utils.utcnow())
    embed.add_field(name="Kanal Adı", value=f"{channel.mention} (`#{channel.name}`)", inline=True)
    embed.add_field(name="Kanal Türü", value=str(channel.type).upper(), inline=True)
    embed.add_field(name="Oluşturan Yetkili", value=acan_yetkili, inline=False)
    
    if channel.category:
        embed.add_field(name="Bulunduğu Kategori", value=channel.category.name, inline=True)

    await log_kanali.send(embed=embed)


# --- 3. KANAL SİLME LOGU (KİM SİLDİ) ---
@bot.event
async def on_guild_channel_delete(channel):
    log_kanali = bot.get_channel(LOG_KANAL_ID)
    if not log_kanali:
        return

    # Kanalı silen kişiyi bul
    silen_yetkili = "Bilinmiyor"
    await asyncio.sleep(1)
    async for entry in channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_delete):
        if entry.target.id == channel.id:
            silen_yetkili = entry.user.mention
            break

    embed = discord.Embed(title="🗑️ Kanal Silindi", color=discord.Color.red(), timestamp=discord.utils.utcnow())
    embed.add_field(name="Silinen Kanal", value=f"`#{channel.name}`", inline=True)
    embed.add_field(name="Kanal Türü", value=str(channel.type).upper(), inline=True)
    embed.add_field(name="Silen Yetkili", value=silen_yetkili, inline=False)

    await log_kanali.send(embed=embed)


# --- 4. MESAJ SİLME VE DÜZENLEME LOGLARI ---
@bot.event
async def on_message_delete(message):
    if message.author.bot or message.guild is None:
        return
    log_kanali = bot.get_channel(LOG_KANAL_ID)
    if log_kanali:
        embed = discord.Embed(title="🗑️ Mesaj Silindi", color=discord.Color.dark_red(), timestamp=discord.utils.utcnow())
        embed.add_field(name="Mesaj Sahibi", value=message.author.mention, inline=True)
        embed.add_field(name="Kanal", value=message.channel.mention, inline=True)
        embed.add_field(name="İçerik", value=message.content if message.content else "*Metinsiz mesaj*", inline=False)
        await log_kanali.send(embed=embed)

@bot.event
async def on_message_edit(before, after):
    if before.author.bot or before.guild is None or before.content == after.content:
        return
    log_kanali = bot.get_channel(LOG_KANAL_ID)
    if log_kanali:
        embed = discord.Embed(title="📝 Mesaj Düzenlendi", color=discord.Color.orange(), timestamp=discord.utils.utcnow())
        embed.add_field(name="Mesaj Sahibi", value=before.author.mention, inline=True)
        embed.add_field(name="Kanal", value=before.channel.mention, inline=True)
        embed.add_field(name="Eski Mesaj", value=before.content, inline=False)
        embed.add_field(name="Yeni Mesaj", value=after.content, inline=False)
        await log_kanali.send(embed=embed)
# --- 5. ÜYE KATILIM LOGU (SUNUCUYA BİRİ GİRDİĞİNDE) ---
@bot.event
async def on_member_join(member):
    log_kanali = bot.get_channel(LOG_KANAL_ID)
    if not log_kanali:
        return

    embed = discord.Embed(
        title="📥 Üye Katıldı",
        color=discord.Color.green(),
        timestamp=discord.utils.utcnow()
    )
    # Üyenin profil fotoğrafını sağ üst köşeye küçük resim olarak ekler
    embed.set_thumbnail(url=member.display_avatar.url)
    
    embed.add_field(name="Kullanıcı", value=f"{member.mention} (`{member.name}`)", inline=False)
    embed.add_field(name="Kullanıcı ID", value=f"`{member.id}`", inline=True)
    embed.add_field(name="Hesap Oluşturma Tarihi", value=member.created_at.strftime("%d/%m/%Y %H:%M"), inline=True)
    embed.set_footer(text=f"Güncel Üye Sayısı: {member.guild.member_count}")
    
    await log_kanali.send(embed=embed)


# --- 6. ÜYE AYRILIŞ LOGU (SUNUCUDAN BİRİ ÇIKTIĞINDA / ATILDIĞINDA) ---
@bot.event
async def on_member_remove(member):
    log_kanali = bot.get_channel(LOG_KANAL_ID)
    if not log_kanali:
        return

    embed = discord.Embed(
        title="📤 Üye Ayrıldı",
        color=discord.Color.light_grey(),
        timestamp=discord.utils.utcnow()
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    
    embed.add_field(name="Kullanıcı", value=f"{member.name} (`{member.mention}`)", inline=False)
    embed.add_field(name="Kullanıcı ID", value=f"`{member.id}`", inline=True)
    embed.set_footer(text=f"Kalan Üye Sayısı: {member.guild.member_count}")
    
    await log_kanali.send(embed=embed)

# --- KICK (SUNUCUDAN ATMA) KOMUTU ---
@bot.command()
@commands.has_permissions(kick_members=True) # Sadece Üyeleri At yetkisi olanlar kullanabilir
async def kick(ctx, member: discord.Member, *, sebep: str = "Sebep belirtilmedi"):
    # Yetkilinin kendisini veya botu atmaya çalışmasını engelleme
    if member.id == ctx.author.id:
        await ctx.send("Kendinizi sunucudan atamazsınız!", delete_after=5)
        return
    if member.id == bot.user.id:
        await ctx.send("Beni sunucudan atamazsınız!", delete_after=5)
        return
    
    # Yetkilinin rol hiyerarşisini kontrol etme (Alt roldeki biri üst roldekini atamasın)
    if ctx.author.top_role <= member.top_role and ctx.guild.owner_id != ctx.author.id:
        await ctx.send("Sizinle aynı veya sizden daha yüksek roldeki birini sunucudan atamazsınız!", delete_after=5)
        return

    # 1. Kullanıcıya atılma sebebini DM yoluyla bildir
    try:
        embed_dm = discord.Embed(
            title="🚫 Sunucudan Atıldınız",
            description=f"**{ctx.guild.name}** sunucusundan atıldınız.",
            color=discord.Color.red()
        )
        embed_dm.add_field(name="Sizi Atan Yetkili", value=ctx.author.name, inline=True)
        embed_dm.add_field(name="Atılma Nedeni", value=sebep, inline=True)
        await member.send(embed=embed_dm)
    except discord.Forbidden:
        # Kullanıcının DM kutusu kapalıysa hata vermemesi için pas geçiyoruz
        pass

    # 2. Kullanıcıyı sunucudan kickle
    try:
        await member.kick(reason=f"Yetkili: {ctx.author.name} | Sebep: {sebep}")
        
        # Komutun yazıldığı kanala onay mesajı gönder
        await ctx.send(f"✅ {member.mention} başarıyla sunucudan atıldı. (Sebep: {sebep})")
        
        # 3. Log kanalına detaylı bilgi gönder
        log_kanali = bot.get_channel(LOG_KANAL_ID) # Yukarıda tanımladığınız ID'yi kullanır
        if log_kanali:
            embed_log = discord.Embed(
                title="🛡️ Üye Sunucudan Atıldı (Kick)",
                color=discord.Color.red(),
                timestamp=discord.utils.utcnow()
            )
            embed_log.set_thumbnail(url=member.display_avatar.url)
            embed_log.add_field(name="Atılan Kullanıcı", value=f"{member.mention} (`{member.name}`)", inline=False)
            embed_log.add_field(name="Kullanıcı ID", value=f"`{member.id}`", inline=True)
            embed_log.add_field(name="Atan Yetkili", value=ctx.author.mention, inline=True)
            embed_log.add_field(name="İşlem Nedeni", value=sebep, inline=False)
            await log_kanali.send(embed=embed_log)
            
    except discord.Forbidden:
        await ctx.send("❌ Bu kullanıcıyı atmaya yetkim yetmiyor! Botun rolünü sunucu ayarlarından daha üste taşıyın.")

# --- KICK KOMUTU HATA YAKALAYICI ---
@kick.error
async def kick_error(ctx, error):
    # Eğer komutu kullanan kişinin yetkisi yoksa
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("⛔ Bu komutu kullanmak için `Üyeleri At (Kick Members)` yetkisine sahip olmalısınız!", delete_after=5)
    # Eğer kullanıcı etiketlenmediyse veya yanlış yazıldıysa
    elif isinstance(error, commands.MissingRequiredArgument) or isinstance(error, commands.MemberNotFound):
        await ctx.send("❓ Kullanım Şekli: `!kick @kullanıcı [sebep]`", delete_after=5)

# --- BAN (SUNUCUDAN YASAKLAMA) KOMUTU ---
@bot.command()
@commands.has_permissions(ban_members=True) # Sadece Üyeleri Yasakla yetkisi olanlar kullanabilir
async def ban(ctx, member: discord.Member, *, sebep: str = "Sebep belirtilmedi"):
    # Yetkilinin kendisini veya botu banlamaya çalışmasını engelleme
    if member.id == ctx.author.id:
        await ctx.send("Kendinizi sunucudan yasaklayamazsınız!", delete_after=5)
        return
    if member.id == bot.user.id:
        await ctx.send("Beni sunucudan yasaklayamazsınız!", delete_after=5)
        return
    
    # Yetkilinin rol hiyerarşisini kontrol etme
    if ctx.author.top_role <= member.top_role and ctx.guild.owner_id != ctx.author.id:
        await ctx.send("Sizinle aynı veya sizden daha yüksek roldeki birini sunucudan yasaklayamazsınız!", delete_after=5)
        return

    # 1. Kullanıcıya banlanma sebebini DM yoluyla bildir
    try:
        embed_dm = discord.Embed(
            title="🔨 Sunucudan Yasaklandınız",
            description=f"**{ctx.guild.name}** sunucusundan kalıcı olarak yasaklandınız.",
            color=discord.Color.dark_red()
        )
        embed_dm.add_field(name="Sizi Yasaklayan Yetkili", value=ctx.author.name, inline=True)
        embed_dm.add_field(name="Yasaklanma Nedeni", value=sebep, inline=True)
        await member.send(embed=embed_dm)
    except discord.Forbidden:
        # Kullanıcının DM kutusu kapalıysa hata vermemesi için pas geçiyoruz
        pass

    # 2. Kullanıcıyı sunucudan kalıcı olarak banla
    try:
        await member.ban(delete_message_seconds=604800, reason=f"Yetkili: {ctx.author.name} | Sebep: {sebep}")
        # Not: delete_message_seconds=604800 parametresi, banlanan kişinin son 7 gündeki tüm mesajlarını temizler.
        
        # Komutun yazıldığı kanala onay mesajı gönder
        await ctx.send(f"🔨 {member.mention} başarıyla sunucudan yasaklandı. (Sebep: {sebep})")
        
        # 3. Log kanalına detaylı bilgi gönder
        log_kanali = bot.get_channel(LOG_KANAL_ID) # Yukarıda tanımladığınız ID'yi kullanır
        if log_kanali:
            embed_log = discord.Embed(
                title="🛡️ Üye Sunucudan Yasaklandı (Ban)",
                color=discord.Color.dark_red(),
                timestamp=discord.utils.utcnow()
            )
            embed_log.set_thumbnail(url=member.display_avatar.url)
            embed_log.add_field(name="Yasaklanan Kullanıcı", value=f"{member.mention} (`{member.name}`)", inline=False)
            embed_log.add_field(name="Kullanıcı ID", value=f"`{member.id}`", inline=True)
            embed_log.add_field(name="Yasaklayan Yetkili", value=ctx.author.mention, inline=True)
            embed_log.add_field(name="İşlem Nedeni", value=sebep, inline=False)
            await log_kanali.send(embed=embed_log)
            
    except discord.Forbidden:
        await ctx.send("❌ Bu kullanıcıyı yasaklamaya yetkim yetmiyor! Botun rolünü sunucu ayarlarından daha üste taşıyın.")

# --- BAN KOMUTU HATA YAKALAYICI ---
@ban.error
async def ban_error(ctx, error):
    # Eğer komutu kullanan kişinin yetkisi yoksa
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("⛔ Bu komutu kullanmak için `Üyeleri Yasakla (Ban Members)` yetkisine sahip olmalısınız!", delete_after=5)
    # Eğer kullanıcı etiketlenmediyse veya yanlış yazıldıysa
    elif isinstance(error, commands.MissingRequiredArgument) or isinstance(error, commands.MemberNotFound):
        await ctx.send("❓ Kullanım Şekli: `!ban @kullanıcı [sebep]`", delete_after=5)

    await ctx.send(embed=embed, view=CeteBaskinView())

import os  # Bu satır kodunuzun en üstünde yoksa mutlaka ekleyin

# --- SUNUCU DURUMU VE BAĞLAN PANELİ ---
class SunucuBaglanView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        # Tıklandığında doğrudan Roblox oyununa yönlendiren link_button
        self.add_item(discord.ui.Button(
            label="Sunucuya Bağlan", 
            style=discord.ButtonStyle.link, 
            url="https://roblox.com/share?v=v2&code=5ihdm3h6nkz4fd", 
            emoji="🎮"
        ))

@bot.command()
async def start(ctx):
    # main.py dosyasının çalıştığı klasörün tam yolunu otomatik bulur
    mevcut_klasor = os.path.dirname(os.path.abspath(__file__))
    resim_yolu = os.path.join(mevcut_klasor, "milli_logo.png")

    # Resim dosyası kontrolü
    if not os.path.exists(resim_yolu):
        await ctx.send(f"❌ Hata: `milli_logo.png` bulunamadı!\nLütfen resmi şu konuma taşıyın:\n`{resim_yolu}`")
        return

    # Klasördeki resmi Discord'a yüklemek üzere hazırlıyoruz
    dosya = discord.File(resim_yolu, filename="milli_logo.png")

    # Yeşil temalı şık embed paneli (Kanal ID'si tıklanabilir formatta)
    embed = discord.Embed(
        title="Milli Roleplay",
        description=(
            "Sunucumuzda Roleplay Başlamıştır...\n"
            "**Giriş Sağlayabilirsiniz.** 🛑\n\n"
            "**Sunucu Durumu : Aktif** 🟢\n\n"
            "**Sunucu Kodu : xdiftb8h**\n\n"
            "Sunucuya Nasıl Girilir ❓ : 📢 🔊 ❓ <#1520784904324120838> Kanalı Üzerinden Öğrenebilirsiniz."
        ),
        color=discord.Color.from_rgb(46, 204, 113) # Canlı yeşil tonu
    )
    
    # Yüklenen resmi tasarıma ekliyoruz
    embed.set_image(url="attachment://milli_logo.png")
    
    # Sunucu profil resmini sağ üst köşeye ikon olarak ekler
    if ctx.guild.icon:
        embed.set_thumbnail(url=ctx.guild.icon.url)
    
    # 1. Önce paneli ve butonu gönderiyoruz
    await ctx.send(file=dosya, embed=embed, view=SunucuBaglanView())
    
    # 2. Hemen ardından herkesi etiketleyen mesajı gönderiyoruz
    await ctx.send(content="@everyone")

import re
from datetime import timedelta
import discord

# --- DEVASA TÜRKÇE VE İNGİLİZCE KÜFÜR/ARGO LİSTESİ ---
# Not: Sistem harfleri otomatik dönüştürdüğü için buraya kelimelerin 
# Türkçe karakter içermeyen, en düz halleri yazılmıştır.
KUFUR_LISTESI = [
    # Ana Küfürler, Argo ve Hakaretler
    "pic", "sik", "orospu", "oc", "amk", "aq", "got", "yarrak", "amcik", "gavat",
    "pezevenk", "orospucocugu", "siktir", "ibne", "pust", "kahpe", "yavsak", "meme",
    "pic kurusu", "gto", "g0t", "yrk", "orosbu", "orbcocu", "skm", "amq", "amc",
    "piclik", "sokuk", "kaltak", "fahise", "kasar", "suruk", "bok", "bokluk", 
    "manyak", "salak", "gerizekali", "aptal", "keriz", "enayi", "it", "kopek",
    "godos", "slak", "grzkli", "embesil", "zoofili", "ensest", "porno", "gto",
    "amk", "aq", "sg", "oc", "skm", "amq", "anani", "ananiz", "bacinizi", "sulaleni",
    "31", "sksn", "sikerim", "sikeyim", "siktirgit", "sktg", "ocogu", "asg","oe","Oe"
    
    # İngilizce / Global Küfürler
    "fuck", "bitch", "bitchs", "ass", "asshole", "dick", "pussy", "slut", "cunt", 
    "motherfucker", "bastard", "whore", "nigga", "nigger", "shit", "wanker"
]

@bot.event
async def on_message(message):
    # Botun kendi mesajlarını ve DM mesajlarını görmezden gel
    if message.author.bot or message.guild is None:
        return

    # Eğer mesajı atan kişi Yönetici ise filtreleri atla
    if message.author.guild_permissions.administrator:
        await bot.process_commands(message)
        return

    # 1. Adım: Mesajı tamamen küçük harfe çevir, boşlukları ve özel karakterleri (. , / - * vb.) sil
    mesaj_analiz = re.sub(r"[^\w\s]", "", message.content.lower()).replace(" ", "")

    # 2. Adım: Filtre aşmak için kullanılan sayıları ve benzer harfleri eşitle (Ö-O, Ü-U, 0-O, 3-E vb.)
    harf_haritasi = str.maketrans({
        'ö': 'o', 'o': 'o', '0': 'o',
        'ü': 'u', 'u': 'u',
        'ı': 'i', 'i': 'i', '1': 'i',
        'ç': 'c', 'c': 'c',
        'ş': 's', 's': 's', '$': 's',
        'ğ': 'g', 'g': 'g',
        '3': 'e', '4': 'a'
    })
    mesaj_analiz = mesaj_analiz.translate(harf_haritasi)

    # 3. Adım: Küfür Kontrolü
    kufur_tespit = False
    for kufur in KUFUR_LISTESI:
        if kufur in mesaj_analiz:
            kufur_tespit = True
            break

    # --- KÜFÜR TESPİT EDİLDİYSE ---
    if kufur_tespit:
        try:
            # Küfürlü mesajı anında sil
            await message.delete()
            
            # Kullanıcıyı 10 dakika sustur (Timeout)
            sure = timedelta(minutes=10)
            await message.author.timeout(sure, reason="Küfürlü veya argo kelime kullanımı")
            
            # Kanala uyarı mesajı gönder (10 saniye sonra otomatik silinir)
            await message.channel.send(
                f"🚫 {message.author.mention}, sunucuda küfür/argo kullanımı yasaktır! **10 dakika** susturuldun.", 
                delete_after=10
            )
            
            # Log kanalına gönder
            log_kanali = bot.get_channel(LOG_KANAL_ID)
            if log_kanali:
                embed_log = discord.Embed(
                    title="🛡️ Otomatik Susturma (Küfür)",
                    color=discord.Color.red(),
                    timestamp=discord.utils.utcnow()
                )
                embed_log.add_field(name="Susturulan Kullanıcı", value=f"{message.author.mention} (`{message.author.name}`)", inline=True)
                embed_log.add_field(name="Kanal", value=message.channel.mention, inline=True)
                embed_log.add_field(name="Yazılan Orijinal Mesaj", value=f"||{message.content}||", inline=False)
                embed_log.add_field(name="Süre / Sebep", value="10 Dakika / Küfür", inline=False)
                await log_kanali.send(embed=embed_log)
            return
        except discord.Forbidden:
            print(f"Yetki Hatası: Küfür eden {message.author.name} susturulamadı. Botun yetkisi yetersiz.")

    # Botun diğer normal komutlarının çalışması için gerekli satır
    await bot.process_commands(message)

# --- BOTA SESE GİRME KOMUTU ---
@bot.command()
async def ses(ctx):
    # 1. Komutu yazan kişinin bir ses kanalında olup olmadığını kontrol et
    if ctx.author.voice is None or ctx.author.voice.channel is None:
        await ctx.send("❌ Bu komutu kullanmak için önce bir ses kanalına katılmalısınız!", delete_after=5)
        return

    # Kullanıcının bulunduğu ses kanalını al
    kullanici_ses_kanali = ctx.author.voice.channel

    # 2. Bot zaten o sunucuda bir ses kanalında mı kontrol et
    if ctx.voice_client is not None:
        # Eğer bot zaten kullanıcının olduğu kanaldaysa tekrar bağlanmaya çalışmasın
        if ctx.voice_client.channel.id == kullanici_ses_kanali.id:
            await ctx.send(f"🎵 Zaten sizinle aynı ses kanalındayım! ({kullanici_ses_kanali.mention})", delete_after=5)
            return
        
        # Bot başka bir ses kanalındaysa kullanıcının kanalına taşınsın (Taşıma işlemi)
        await ctx.voice_client.move_to(kullanici_ses_kanali)
        await ctx.send(f"🚀 Başarıyla {kullanici_ses_kanali.mention} ses kanalına geçiş yaptım!")
    else:
        # Bot hiçbir ses kanalında değilse sıfırdan kanala bağlansın
        await kullanici_ses_kanali.connect()
        await ctx.send(f"🔊 Başarıyla {kullanici_ses_kanali.mention} ses kanalına giriş yaptım!")

@bot.command()
async def izle(ctx, *, neden: str):
    """
    Kullanım: !izle <neden>
    Botun durumunu 'Yayında' olarak değiştirir ve nedenini yazar.
    """
    # Twitch veya YouTube linki zorunludur (Rastgele bir link koyabilirsiniz)
    yayin_linki = "https://twitch.tv/milli_rp" 
    
    # Yayın aktivitesini oluşturma
    aktivite = discord.Streaming(name=neden, url=yayin_linki)
    
    # Botun durumunu güncelleme
    await bot.change_presence(activity=aktivite)
    
    # Kanala bilgilendirme mesajı gönderme
    await ctx.send(f"🟣 Bot durumu güncellendi! Şu an izlenen: **{neden}**")

# Botun hazır olduğunu belirten log
@bot.event
async def on_ready():
    print(f"{bot.user.name} sikici tayfa hazır!")

# Botu çalıştırma (En alttaki kısım)
# bot.run(os.getenv("DISCORD_TOKEN"))

# 3. EN ALTTA DA BOTU ÇALIŞTIRIN
bot.run(os.getenv("DISCORD_TOKEN"))
