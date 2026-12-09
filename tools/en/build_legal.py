import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from legal_head import page
PRIV='''<h1>Privacy Policy</h1>
<p class="updated">Effective date: to be set on publication · Version 1.0 (English)</p>
<div class="intro">Ishimon Zukan is a small family project run by an individual developer in Japan. It is a beta game where you photograph rocks and AI turns them into Stone Monsters. <b>It is designed for families: a parent or guardian sets it up and plays together with children.</b> Please read this policy together with your child.</div>

<h2>1. Who we are</h2>
<p>Ishimon Zukan ("the Game", ishimonzukan.com) is operated by an individual developer in Japan ("we"). Contact: <a href="mailto:info@ishimonzukan.com">info@ishimonzukan.com</a> (backup: <a href="mailto:ishimonzukan@gmail.com">ishimonzukan@gmail.com</a>).</p>

<h2>2. Who the Game is for</h2>
<ul>
<li>The English version is intended to be used by <b>a parent or guardian together with their children</b>.</li>
<li>Signing in with Google must be done by a parent or guardian, using the parent's own Google account. Children under 13 should not create an account or sign in by themselves.</li>
<li>You can play without signing in. In that case, your collection is stored only on your device.</li>
</ul>

<h2>3. Information we collect</h2>
<table>
<tr><th>Information</th><th>When</th><th>How it is used and stored</th></tr>
<tr><td>Google account email, display name and profile image URL</td><td>Only if a parent signs in</td><td>To save your collection to your account (Firebase). Not shown to other users.</td></tr>
<tr><td>Rock photos you take</td><td>When you create a Stone Monster</td><td>Sent to the AI to read the rock's color, shape and texture. If signed in, saved to your account as part of the memory; if not, kept only on your device.</td></tr>
<tr><td>Place name (city/town level)</td><td><b>Off by default.</b> Only if a parent turns it on in Settings</td><td>We convert your position to a city-level name at the moment of capture and then discard the coordinates. GPS coordinates are never stored.</td></tr>
<tr><td>Game data</td><td>While playing</td><td>Your collection, evolution history, items and settings, so the game works.</td></tr>
<tr><td>Basic visit statistics</td><td>When pages load</td><td>Cloudflare Web Analytics, which does not use cookies and does not track you across sites. Google Analytics is <b>not</b> used in the English version.</td></tr>
</table>
<p><b>Please photograph rocks only.</b> Do not take photos of people's faces. We do not use any face recognition.</p>

<h2>4. How we use information</h2>
<ul>
<li>To provide the Game: creating, saving and showing your Stone Monsters and memories.</li>
<li>To improve the Game: only if you turn on "Help development" (see section 5).</li>
<li>To show AI-generated monster images (never your original photos, place or name) on our website as examples.</li>
</ul>
<p>We do not sell personal information, and we do not use it for advertising.</p>

<h2>5. "Help development" mode (optional)</h2>
<p>This switch in Settings is <b>off by default</b>. If a parent turns it on, we may view the photos, AI images, place names and dates of Stone Monsters created after that time, to improve the AI. User names and email addresses are hidden. You can turn it off at any time.</p>

<h2>6. Services we use</h2>
<table>
<tr><th>Service</th><th>Provider</th><th>Purpose</th><th>What is sent</th></tr>
<tr><td>Firebase Authentication / Cloud Firestore</td><td>Google</td><td>Sign-in and saving game data</td><td>Account info and game data (signed-in users only)</td></tr>
<tr><td>Cloudflare Workers</td><td>Cloudflare</td><td>Securely relaying requests to the AI services</td><td>Passes data through; does not store photos</td></tr>
<tr><td>Claude API</td><td>Anthropic</td><td>Reading the rock photo and designing the monster</td><td>The rock photo</td></tr>
<tr><td>Replicate (main), DeepInfra and Pollinations (backup)</td><td>Each provider</td><td>Drawing the monster image</td><td>A text description only (no photos)</td></tr>
<tr><td>Nominatim</td><td>OpenStreetMap</td><td>Turning a position into a city-level place name</td><td>Position at the moment of capture (only if place names are on)</td></tr>
<tr><td>Cloudflare Web Analytics</td><td>Cloudflare</td><td>Cookie-free visit statistics</td><td>Page views</td></tr>
</table>
<p>According to Anthropic's published policy, data sent through its API is not used to train its models by default. We share information with others only where required by law or with your consent.</p>

<h2>7. Payments</h2>
<p>The Game is free and currently has no purchases. If we ever add paid items, they will be sold only to parents, outside the children's game screens, with a parent check, and this policy will be updated first.</p>

<h2>8. Keeping and deleting data</h2>
<ul>
<li>Data is kept while you use the Game.</li>
<li>A parent can delete all data at any time from Settings → "Reset all data". Deleted data cannot be restored.</li>
<li>You can also email us to request access to or deletion of your child's data. We will respond as soon as we can.</li>
<li>Signing out from Settings disconnects the Game from your Google account.</li>
</ul>

<h2>9. Storage on your device</h2>
<p>We use your browser's local storage to keep your settings and, if you are not signed in, your collection. We do not use advertising or tracking cookies.</p>

<h2>10. Children's privacy</h2>
<div class="kids">
<p>The Game was made by a parent for his own children, and we take children's privacy seriously. We follow the ideas of the US Children's Online Privacy Protection Act (COPPA) and Article 8 of the EU GDPR. This does not mean the Game is certified under those laws.</p>
<ul>
<li>We do not knowingly allow children under 13 to create an account. If we learn that a child under 13 has signed in without a parent, we will delete that account's data.</li>
<li>Location is off by default and never more precise than a city or town.</li>
<li>No advertising, no tracking cookies, no chat with strangers.</li>
<li>Parents can review and delete their child's data at any time.</li>
</ul>
</div>

<h2>11. AI-generated images</h2>
<p>You may use your Stone Monster images for personal purposes (sharing with family and friends, posting on social media, printing). Please contact us before any commercial use. See the <a href="/en/terms.html">Terms of Use</a> for details.</p>

<h2>12. Changes</h2>
<p>We may update this policy. We will announce important changes in the Game or on this website. The Japanese version is the original; if the two versions differ, the Japanese version prevails.</p>

<h2>13. Contact</h2>
<p><a href="mailto:info@ishimonzukan.com">info@ishimonzukan.com</a> (backup: <a href="mailto:ishimonzukan@gmail.com">ishimonzukan@gmail.com</a>). As this is a personal project, replies may take some time.</p>
'''
TERMS='''<h1>Terms of Use</h1>
<p class="updated">Effective date: to be set on publication · Version 1.0 (English)</p>
<div class="intro">These terms set out how you may use Ishimon Zukan. By using the Game you agree to these terms and to our <a href="/en/privacy.html">Privacy Policy</a>. <b>The Game is meant to be set up by a parent or guardian and played together with children.</b></div>

<h2>1. About the Game</h2>
<p>Ishimon Zukan is a beta, personal project run by an individual developer in Japan. Features may be added, changed or removed at any time, game data may be lost because of bugs or changes, and replies to questions may take time.</p>

<h2>2. Who may use the Game</h2>
<ul>
<li>Accounts (Google sign-in) must be created by an adult using their own Google account.</li>
<li>Children may play under the supervision of the parent or guardian who agreed to these terms.</li>
</ul>

<h2>3. Accounts</h2>
<p>Keep your Google account secure. Do not share your account or use someone else's.</p>

<h2>4. What you must not do</h2>
<ul>
<li>Break the law or harm other people's rights.</li>
<li>Upload photos of people's faces, or inappropriate content (violent, sexual, discriminatory, etc.).</li>
<li>Upload photos you do not have the right to use.</li>
<li>Attack, tamper with, or automate access to the Game's systems.</li>
<li>Use the Game commercially without our permission.</li>
</ul>
<p>We may suspend accounts or delete data that breaks these rules.</p>

<h2>5. Your photos</h2>
<p>Only upload photos you took yourself, or have the right to use. Photos are handled as described in the Privacy Policy.</p>

<h2>6. AI-generated Stone Monster images</h2>
<ul>
<li>You may use your Stone Monster images for personal purposes, such as sharing with family and friends, posting on social media, or printing. Mentioning "Ishimon Zukan" is appreciated but not required.</li>
<li>We may use generated images (never your original photos) to provide, improve and promote the Game.</li>
<li>Please contact us before any commercial use (selling, advertising, merchandise).</li>
<li>AI images may by chance resemble other works, and copyright rules for AI images differ by country. These terms grant you a right to use the images; they do not decide legal ownership of copyright.</li>
</ul>

<h2>7. Intellectual property</h2>
<p>The Game, its characters, artwork and software belong to the operator or the rightful owners. You may not copy, modify or distribute the Game without permission.</p>

<h2>8. Data</h2>
<p>A parent can delete all data at any time from Settings → "Reset all data". Deleted data cannot be restored.</p>

<h2>9. Safety outdoors</h2>
<p>Look for rocks safely. Do not use your phone while walking near traffic or water. Children should not enter rivers or the sea without an adult, and nobody should go near rivers after heavy rain. Follow local rules, including places where taking rocks is not allowed. Please leave rocks where you found them.</p>

<h2>10. Disclaimer</h2>
<p>The Game is provided "as is", without warranties of any kind. To the extent permitted by law, we are not liable for any loss arising from using or being unable to use the Game, including loss of data. The Game relies on outside services (Google, Cloudflare, Anthropic, Replicate and others), and parts of it may stop working if those services change or stop.</p>

<h2>11. Changes and suspension</h2>
<p>We may change or stop the Game, or change these terms. Important changes will be announced in the Game or on this website. Continuing to use the Game means you accept the updated terms.</p>

<h2>12. Governing law</h2>
<p>These terms are governed by the laws of Japan. The court with jurisdiction over the operator's location has exclusive jurisdiction over any disputes. The Japanese version is the original; if the two versions differ, the Japanese version prevails.</p>

<h2>13. Contact</h2>
<p><a href="mailto:info@ishimonzukan.com">info@ishimonzukan.com</a> (backup: <a href="mailto:ishimonzukan@gmail.com">ishimonzukan@gmail.com</a>)</p>
'''
open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'en/privacy.html'),'w').write(page('Privacy Policy','How Ishimon Zukan handles photos, location and game data. Designed for families: a parent sets it up and plays together with children.','/en/privacy.html','/privacy.html',PRIV))
open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),'en/terms.html'),'w').write(page('Terms of Use','The terms for using Ishimon Zukan, a free family game that turns photos of rocks into Stone Monsters.','/en/terms.html','/terms.html',TERMS))
print('ok')
