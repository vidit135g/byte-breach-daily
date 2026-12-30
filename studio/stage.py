"""Copy approved drafts into the publishing folders."""
import json, os, shutil
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
APP = 'https://play.google.com/store/apps/details?id=com.asbsolute.secureaware'
FOLLOW = 'Follow @theabsolutecorporation for daily security news.'
CAR = {
 '2026-12-30-breaches': ('weekly', 'This week in breaches: India and the world, plus one thing you can do about each. 👇\n\nAxis Bank, Bank of Maharashtra, SonicWall, W3C, Apple and Maybank.\n\nSave it and send it to someone who still has not updated their phone.\n\n' + FOLLOW + '\n\nSources: Reuters via SRN News, Deccan Herald, Outlook India, The Hacker News, SecurityWeek, CSO Online, 9to5Mac, Malay Mail, The Star\n\n#cybersecurity #databreach #infosec #banking #zeroday #securitynews #techindia #cybersecurityawareness'),
 '2026-12-31-ai-phishing': ('phishing', 'The scam now sounds like someone you know. CERT-In has warned about AI-powered phishing: fake messages, voices and video. Six habits that help. 👇\n\nMoney lost in India? Call 1930 and your bank.\n\n' + FOLLOW + '\n\nSource: CERT-In advisory "AI-Powered Phishing", as reported by The420 and others\n\n#cybersecurity #phishing #scamalert #deepfake #certin #cyberfraud #onlinesafety #cybersecurityawareness'),
 '2027-01-01-secureaware': ('secureaware', 'Pause. Check. Then act. 🛡️\n\nSecureAware is our free Android app: practise scam scenarios, read security updates with their sources, and see what to do if something already happened. English and Hindi.\n\nGet it on Google Play: ' + APP + '\n(or search "SecureAware")\n\nIndependent app, not affiliated with any government.\n\n#cybersecurity #scamalert #onlinesafety #upi #cyberfraud #androidapp #cybersecurityawareness #techindia'),
}
REEL = {
 'secureaware-promo': ('secureaware', 'What would you do if a message said your account gets blocked today? 👀\n\nSecureAware is our free app to practise spotting scams before one reaches you.\n\nSearch "SecureAware" on Google Play: ' + APP + '\n\nIndependent app, not affiliated with any government.\n\n#scamalert #cybersecurity #onlinesafety #upi #cyberfraud #androidapp #cybersecurityawareness #techindia'),
 'voice-clone': ('voiceclone', 'It sounds exactly like someone you love. It may not be. 📞\n\n1. Hang up\n2. Call back on the number you saved\n3. Agree on a family code word\n\nMoney already gone in India? Call 1930 and your bank. Send this to your family.\n\n' + FOLLOW + '\n\n#scamalert #voicecloning #deepfake #aiscam #cyberfraud #onlinesafety #cybersecurity #cybersecurityawareness'),
}
for name, (src, cap) in CAR.items():
    d = f'editions/{name}'; os.makedirs(d, exist_ok=True)
    slides = sorted(os.listdir(f'studio/out/{src}'))
    for s in slides: shutil.copy(f'studio/out/{src}/{s}', f'{d}/{s}')
    assert len(cap) <= 2200 and cap.count('#') <= 30
    json.dump({'slides': slides, 'caption': cap}, open(f'{d}/manifest.json', 'w'), ensure_ascii=False, indent=1)
for name, (src, cap) in REEL.items():
    for d in ('extra/queue', 'extra/media', 'extra/posted'): os.makedirs(d, exist_ok=True)
    json.dump({'caption': cap}, open(f'extra/queue/{name}.json', 'w'), ensure_ascii=False, indent=1)
    shutil.copy(f'studio/out/{src}.mp4', f'extra/media/{name}.mp4')
open('extra/posted/.gitkeep', 'w').close()
