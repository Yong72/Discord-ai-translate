import discord
import google.generativeai as genai
import os
from dotenv import load_dotenv

# .env 파일에서 환경 변수를 불러옵니다.
load_dotenv()

# 환경 변수에서 디스코드 봇 토큰과 Gemini API 키를 가져옵니다.
DISCORD_BOT_TOKEN = os.getenv('DISCORD_BOT_TOKEN')
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# 키 값이 제대로 로드되었는지 확인 (둘 중 하나라도 없으면 에러 메시지 출력 후 종료)
if not DISCORD_BOT_TOKEN or not GEMINI_API_KEY:
    print("오류: .env 파일에 DISCORD_BOT_TOKEN과 GEMINI_API_KEY를 설정해주세요.")
    exit()

# Gemini API 설정
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash-lite')

# 디스코드 봇 설정 (이하 코드는 동일합니다)
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    """봇이 성공적으로 로그인했을 때 실행되는 이벤트 핸들러"""
    print(f'{client.user}으로 로그인했습니다!')
    print('봇이 활성화되었습니다. 翻訳を開始します。')

@client.event
async def on_message(message):
    """메시지가 수신될 때마다 실행되는 이벤트 핸들러"""

    # 봇 자신의 메시지는 무시
    if message.author == client.user:
        return

    # 봇이 멘션되었는지 확인
    if client.user.mentioned_in(message):
        
        # 멘션을 제외한 순수 메시지 내용 추출 (두 가지 멘션 형식 모두 처리)
        text_without_mention = message.content.replace(f'<@!{client.user.id}>', '').strip()
        original_text = text_without_mention.replace(f'<@{client.user.id}>', '').strip()
        
        if not original_text:
            await message.reply("번역할 내용을 함께 입력해주세요! (翻訳する内容を一緒に入力してください！)")
            return

        try:
            # Gemini API에 전달할 프롬프트 구성
            prompt = f"""
            당신은 한국어와 일본어 번역 전문가입니다. 다음 문장을 번역해주세요.
            - 입력 문장이 한국어이면 일본어로 번역합니다.
            - 입력 문장이 일본어이면 한국어로 번역합니다.
            - 번역 결과 외에 다른 설명이나 문구는 절대 추가하지 마세요.
            - 오직 번역된 텍스트만 출력해야 합니다.

            입력 문장: "{original_text}"
            번역 결과:
            """

            # Gemini API 호출하여 번역 결과 생성
            response = await model.generate_content_async(prompt)
            translated_text = response.text.strip()

            # 번역 결과를 원본 메시지에 답장으로 전송 (멘션 비활성화)
            if translated_text:
                await message.reply(translated_text, mention_author=False) # 이 부분을 수정!
            else:
                await message.reply("번역에 실패했어요. 다시 시도해주세요. (翻訳に失敗しました。もう一度お試しください。)", mention_author=False)

        except Exception as e:
            print(f'오류 발생: {e}')
            await message.reply("번역 중 오류가 발생했습니다. (翻訳中にエラーが発生しました。)", mention_author=False)

        except Exception as e:
            # 오류가 발생했을 때만 터미널에 로그를 남깁니다.
            print(f'오류 발생: {e}')
            await message.reply("번역 중 오류가 발생했습니다. (翻訳中にエラーが発生しました。)")

# 봇 실행
client.run(DISCORD_BOT_TOKEN)