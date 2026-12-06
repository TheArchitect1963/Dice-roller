import discord
import random
from bebidas import bebidas
from mobs import mobs
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
from typing import List
import os

load_dotenv()

def parse_dice_expression(expression: str) -> tuple[int, int, int]:
    """
    Extrai quantidade, dado e modificador de uma expressão no formato XdY+Z.
    Retorna (quantidade, dado, modificador).
    Lança ValueError se o formato for inválido.
    """
    import re
    match = re.match(r'(\d+)d(\d+)([+-]\d+)?', expression.lower())
    if not match:
        raise ValueError("Formato inválido. Use XdY+Z (ex: 1d20+2).")
    
    quantity = int(match.group(1))
    dice = int(match.group(2))
    mod = int(match.group(3) or 0) if match.group(3) else 0
    
    return (quantity, dice, mod)

def roll_dice(quantity: int, dice: int, mod: int) -> dict:
    """
    Rola dados e retorna um dicionário com:
    - resultados (lista de valores),
    - total_bruto (soma dos dados),
    - total_final (soma + modificador).
    """
    results = [random.randint(1, dice) for _ in range(quantity)]
    total_raw = sum(results)
    total_final = total_raw + mod
    
    return {
        "results": results,
        "total_raw": total_raw,
        "total_final": total_final,
        "mod": mod,
        "dice": dice
    }

def build_embed(interaction: discord.Interaction, title: str, description: str, rolls: list[dict], color: int = 0x5865F2) -> discord.Embed:
    """
    Cria um embed padronizado para rolagens.
    `rolls`: Lista de dicionários retornados por roll_dice().
    """
    embed = discord.Embed(
        title=title,
        description=description,
        color=color
    )
    
    thumbnails = {
        100: "https://store.smm.org/cdn/shop/files/245a85f7-0dc9-406f-ad36-e2e4db60aa72.png?v=1706914685",
        20: "https://images.vexels.com/media/users/3/232402/isolated/preview/577188470e86ba1944f70149d08ea858-d20-rpg-golpe-de-dados.png",
        18: "https://cdn.discordapp.com/attachments/775022236389867550/1358158318505431111/d18_upscaled-removebg-preview.png?ex=67f2d300&is=67f18180&hm=199a1f9bc83ea51795716888373c19ca325438287d9487cd562e67a579064b73&",
        15: "https://cdn.discordapp.com/attachments/775022236389867550/1358157707005399060/dice-twenty-faces-one.png?ex=67f2d26e&is=67f180ee&hm=f1edbf933ce03bd36c59e784473b4b6121dfef71641fa6b811bfd1eb6d404256&https://game-icons.net/icons/ffffff/000000/1x1/delapouite/dice-twenty-faces-one.svg",
        12: "https://images.vexels.com/media/users/3/232405/isolated/preview/2756b6ed4ab2b4e7e2c070a061876b8b-d12-rpg-golpe-de-dados.png",
        10: "https://cdn2.iconfinder.com/data/icons/roleplay-and-tabletop-dice-glyph/430/7_glyph-512.png",
        9: "https://cdn.discordapp.com/attachments/775022236389867550/1358159602666967070/d9_upscaled-removebg-preview.png?ex=67f2d432&is=67f182b2&hm=6af2ac5e8cb32159a0fe13c21c7570aa80a372ad227c60d196378a484bd850b9&",
        8: "https://images.vexels.com/media/users/3/232404/isolated/preview/fda92d8391e57c3b0ac16b9d9adc14d9-d8-rpg-golpe-de-dados.png",
        7: "https://cdn.discordapp.com/attachments/775022236389867550/1358160232165019779/d7_upscaled-removebg-preview.png?ex=67f2d4c8&is=67f18348&hm=e4c14bef9e2e38240a4587a5dad12ab2cff24f0a74c6f2cf4d45a40dede34f49&",
        6: "https://images.vexels.com/media/users/3/232403/isolated/preview/ee0a1d4d0c3eafaaf9e1ebc052000311-d6-rpg-golpe-de-dados.png",
        5: "https://cdn.discordapp.com/attachments/775022236389867550/1358160683749081219/d5_upscaled-removebg-preview.png?ex=67f2d534&is=67f183b4&hm=6ab3f9f0097d6fca6a7bf068e2e209b4533db2a67e56bd668f2b0f7e06fb3d46&",
        4: "https://images.vexels.com/media/users/3/232406/isolated/preview/6c9c601abfe8aad6bb82455ff6cbce10-d4-rpg-golpe-de-dados.png",
        3: "https://s3.amazonaws.com/files.thegamecrafter.com/520132d3eabc6413fdb7903ab80a4394abb6c678",
        2: "https://cdn.discordapp.com/attachments/775022236389867550/1358158956542820512/inverted-dice-2.png?ex=67f2d398&is=67f18218&hm=dc477d1cd7dea48b9401964456617fee46329c718f39f9685f296f3c6be78619&"
    }
    
    first_dice = rolls[0]["dice"]
    embed.set_thumbnail(url=thumbnails.get(first_dice, "https://upload.wikimedia.org/wikipedia/commons/3/3a/Dice_icon.png"))
    
    for i, roll in enumerate(rolls, 1):
        embed.add_field(
            name=f"Rolagem {i}: {roll['quantity']}d{roll['dice']} + {roll['mod']}",
            value=f"**Dados:** {', '.join(str(r) for r in roll['results'])}\n"
                  f"**Bruto:** {roll['total_raw']} | **Mod:** {roll['mod']} | **Total:** {roll['total_final']}",
            inline=False
        )
    
    embed.set_footer(text="© Ano, seu RPG")
    embed.set_author(name=interaction.user.name, icon_url="https://www.enworld.org/media/dnd-emblem-png.104999/full")
    
    return embed

class Client(commands.Bot):
    async def on_ready(self):
        print(f"Logged on as {self.user}!")

        try: 
            guild = discord.Object(id=IDDOSERVIDOR)
            synced  = await self.tree.sync(guild=guild)
            print (f"Synced {len(synced)} commands to guild {guild.id}")

        except Exception as e: 
            print(f"Error syncing commands: {e}")


    async def on_message(self, message):
        if message.author == self.user:
            return
        elif message.content.startswith("Olá, NOME DO BOT"):
            await message.channel.send(f"Olá, {message.author.mention}")
        elif message.content.startswith("NOME DO BOT, apresente-se"):
            await message.channel.send(f"Olá, {message.author.mention}! Sou NOME DO BOT, bot para fins diversos mediante o RPG 'NOME DO RPG', de rodar dados a apresentar o menu da taverna mais próxima.")
        elif message.content.startswith("NOME DO BOT, dá um dado da sorte"):
            await message.channel.send(f"{message.author.mention}, pelos poderes de Greyskull estarei torcendo por você, mas posso fazer nada :saluting_face:")
        elif message.content.startswith("NOME DO BOT, tira dados bons do mestre"):
            await message.channel.send(f"{message.author.mention}, roubei todos os dados, aproveita :thumbsup:")
        elif message.content.startswith("Galahad, diagnóstico"):
            await message.channel.send(f"{message.author.mention}, todos sistemas operacionais no momento.")

intents = discord.Intents.default()
intents.message_content = True
client = Client(command_prefix="!", intents=intents)

GUILD_ID = discord.Object(id=IDDOSERVIDOR)

@client.tree.command(name="apagar", description="Limpar chats rapidamente, sem estresse", guild=GUILD_ID)
@commands.has_permissions(manage_messages=True)
async def apagar(ctx, quantidade: int):
    await ctx.channel.purge(limit=quantidade)

@client.tree.command(name="amor", description="Expresse sua gratidão ao mestre", guild=GUILD_ID)
async def amor(interaction: discord.Interaction):
    await interaction.response.send_message("https://tenor.com/view/rickroll-roll-rick-never-gonna-give-you-up-never-gonna-gif-22954713")

@client.tree.command(name="ajuda", description="Veja os comandos disponíveis", guild=GUILD_ID)
async def ajuda(interaction: discord.Interaction):
    embed = discord.Embed(title="Comandos Disponíveis", color=0x5865F2)
    embed.add_field(name="🎲 Dados", value="/rolar", inline=False)
    embed.add_field(name="🍻 Bebidas", value="/taverna", inline=False)
    embed.add_field(name="📚 Utilidades", value="/ajuda", inline=False)
    embed.set_footer(text="© ANO, NOME DO RPG")
    embed.set_author(name=interaction.user.name, icon_url="https://www.enworld.org/media/dnd-emblem-png.104999/full")
    await interaction.response.send_message(embed=embed, ephemeral=True)

@client.tree.command(name="rolar", description="Role dados no formato XdY+Z ou múltiplos dados separados por 'e'", guild=GUILD_ID)
@app_commands.describe(
    expressão="Formato XdY+Z ou múltiplos dados separados por 'e' (ex: 1d20+2 e 4d6)",
    nome="Nome do teste (ex: Percepção)",
    oculto="Se verdadeiro, apenas você verá o resultado"
)
async def rolar_dado(
    interaction: discord.Interaction,
    expressão: str,
    nome: str = "",
    oculto: bool = False
):
    try:
        parts = [part.strip() for part in expressão.split(" e ")]
        rolls = []
        
        for part in parts:
            quantity, dice, mod = parse_dice_expression(part)
            rolls.append({
                **roll_dice(quantity, dice, mod),
                "quantity": quantity
            })
        
        title = f"Rolagem{' - ' + nome if nome else ''}"
        description = f"Você rolou: {expressão}"
        first_roll = rolls[0]
        percent = first_roll["total_final"] / (first_roll["dice"] * first_roll["quantity"])
        color = 0x00FF00 if percent >= 0.9 else 0xFF0000 if percent <= 0.1 else 0xFFD700
        
        embed = build_embed(interaction, title, description, rolls, color)
        await interaction.response.send_message(embed=embed, ephemeral=oculto)
        
    except ValueError as e:
        await interaction.response.send_message(f"❌ {e}", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Erro inesperado: {e}", ephemeral=True)

@client.tree.command(name="rolar_mult", description="Repita a mesma rolagem múltiplas vezes (ex: 4#6d4+4)", guild=GUILD_ID)
@app_commands.describe(
    expressão="Formato X#YdZ+W (ex: 4#6d4+4)",
    nome="Nome do teste (ex: Ataque múltiplo)",
    oculto="Se verdadeiro, apenas você verá o resultado"
)
async def rolar_multiplos(
    interaction: discord.Interaction,
    expressão: str,
    nome: str = "",
    oculto: bool = False
):
    try:
        if "#" not in expressão:
            raise ValueError("Use o formato X#YdZ+W (ex: 3#1d20+5). Para múltiplos dados, use /rolar.")
        
        repetitions, dice_expr = expressão.split("#", 1)
        repetitions = int(repetitions.strip())
        dice_expr = dice_expr.strip()
        
        quantity, dice, mod = parse_dice_expression(dice_expr)
        rolls = []
        
        for _ in range(repetitions):
            rolls.append({
                **roll_dice(quantity, dice, mod),
                "quantity": quantity
            })
        
        title = f"Rolagem Múltipla{' - ' + nome if nome else ''}"
        description = f"Você rolou: {expressão}"
        total_geral = sum(roll["total_final"] for roll in rolls)
        
        embed = build_embed(interaction, title, description, rolls, 0x9370DB)  # Roxo para rolagens múltiplas
        embed.insert_field_at(0, name="📊 Total Geral", value=str(total_geral), inline=False)
        
        await interaction.response.send_message(embed=embed, ephemeral=oculto)
        
    except ValueError as e:
        await interaction.response.send_message(f"❌ {e}", ephemeral=True)
    except Exception as e:
        await interaction.response.send_message(f"❌ Erro inesperado: {e}", ephemeral=True)

@client.tree.command(name="taverna", description="Escolha sua bebida", guild=GUILD_ID)
@app_commands.describe(nome="Digite o nome da bebida (ex: hidromel, cerveja, vinho)")
async def taverna(interaction: discord.Interaction, nome: str):
    nome = nome.lower()
    
    if nome not in bebidas:
        await interaction.response.send_message("Essa bebida não está no nosso estoque. Tente novamente.", ephemeral=True)
        return

    bebida = bebidas[nome]
    embed = discord.Embed(
        title=bebida["nome"],
        url=bebida["url"],
        description="Bebida disponível em tavernas",
        color=bebida["cor"]
    )
    embed.set_thumbnail(url=bebida["thumbnail"])
    embed.add_field(name="Descrição:", value=bebida["descricao"], inline=False)
    embed.add_field(name="Unidade padrão (garrafa/dose):", value=bebida["volume"])
    embed.set_footer(text="© ANO, NOME DO RPG")
    embed.set_author(name=interaction.user.name, icon_url="https://www.enworld.org/media/dnd-emblem-png.104999/full")

    await interaction.response.send_message(embed=embed)

@taverna.autocomplete('nome')
async def bebida_autocomplete(
    interaction: discord.Interaction,
    current: str
) -> List[app_commands.Choice[str]]:
    return [
        app_commands.Choice(name=bebidas[bebida]["nome"], value=bebida)
        for bebida in bebidas.keys()
        if current.lower() in bebida.lower()
    ][:25]  # Limita a 25 sugestões (limite do Discord)

@client.tree.command(name="bestiário", description="Escolha seu mob", guild=GUILD_ID)
@app_commands.describe(nome="Digite o nome da criatura (ex: sereia, dragão, humano)")
async def bestiario(interaction: discord.Interaction, nome: str):
    nome = nome.lower()
    
    if nome not in mobs:
        await interaction.response.send_message("Esta criatura não foi catalogada. Tente novamente.", ephemeral=True)
        return

    mob = mobs[nome]
    embed = discord.Embed(
        title=mob["nome"],
        url=mob["url"],
        description="Mob encontrado em LOCAL",
        color=mob["cor"]
    )
    embed.set_thumbnail(url=mob["thumbnail"])
    embed.add_field(name="Descrição:", value=mob["descricao"], inline=False)
    embed.add_field(name="Breve história: ", value=mob["historia"])
    embed.set_footer(text="© ANO, NOME DO RPG")
    embed.set_author(name=interaction.user.name, icon_url="https://www.enworld.org/media/dnd-emblem-png.104999/full")

    await interaction.response.send_message(embed=embed)

@bestiario.autocomplete('nome')
async def mob_autocomplete(
    interaction: discord.Interaction,
    current: str
) -> List[app_commands.Choice[str]]:
    return [
        app_commands.Choice(name=mobs[mob]["nome"], value=mob)
        for mob in mobs.keys()
        if current.lower() in mob.lower()
    ][:25]

@client.tree.command(name="música", description="Receba uma recomendação de música da maior qualidade", guild=GUILD_ID)
async def Música(interaction: discord.Interaction):
    await interaction.response.send_message("https://youtu.be/dQw4w9WgXcQ")

@client.tree.command(name="repetir", description="Repetirei tudo que disser", guild=GUILD_ID)
async def repetir(interaction: discord.Interaction, repetir: str):
    await interaction.response.send_message(repetir)

client.run(os.getenv("TOKEN"))
