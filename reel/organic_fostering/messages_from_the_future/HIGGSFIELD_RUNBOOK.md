# Organic Fostering reel: "Messages From The Future" · Higgsfield runbook

**Reel:** 9:16, about 25 s. A foster carer in 2033 smiles at messages from Sam, a young man she once fostered.
Time rewinds to 2026: the same woman, younger, nervously sends her first enquiry and gets a reply.

**Split of work**
- Higgsfield: the people and the moments (5 short clips). **No text on any phone screen.**
- Edit (done in code, free): the phone screens with the exact words (`ui/`), the rewind effect, captions,
  piano and sound effects, the end card, optional voiceover.

---

## 0. Settings and rules

| Thing | Setting |
|---|---|
| Image model | **Nano Banana Pro** (model name `nano_banana_2`). Not the one labelled "Nano Banana 2", which is the weaker `nano_banana_flash`. |
| Video model | **Seedance 2.0**, image to video, **5 seconds**, **set resolution to 1080p** (it defaults to 720p) |
| Aspect ratio | **9:16** if offered. If not, use **2:3** and I'll crop. |
| Credits | Check the balance first and use the cost preview on each run. About 6 images and 5 videos. |
| Prompt rules | No "8K / ultra-realistic / masterpiece". No "no AI look". Keep one light direction, light 35mm grain, a muted warm grade. |
| Phone screens | Always **blank, softly glowing**. If any letters or icons appear on a screen, regenerate. |

---

## 1. Character first (so she is the same woman in every shot)

**Image, Nano Banana Pro → save as Soul / reference: `OF_future_carer_ref`**
```
Portrait of a British woman in her early 60s, short silver bob, kind warm eyes, laughter lines, soft cream knit jumper. Window light from the left with gentle falloff, softly blurred kitchen behind, natural skin texture with fine lines, light 35mm grain, muted warm grade, 50mm, f/2.
```
Attach this reference to every shot below. Once the reference is attached, don't describe her face again in the prompts.

---

## 2. Shots (still first, then animate the still)

### Shot 1: `OFF_s1_phone_2033` (the phone lights up)
**Still:**
```
A smartphone lying face-up on a wooden kitchen table beside a mug of tea, the screen softly glowing blank, Saturday morning sunlight from a window on the left falling across the table, dust in the light, a vase of flowers out of focus, light 35mm grain, muted warm grade, 35mm, f/2.8.
```
**Motion (Seedance):** `Slow push in towards the phone, the screen gently brightens, dust drifting in the sunbeam.`

### Shot 2: `OFF_s2_hand_2033` (she picks it up)
**Still:**
```
Close-up of the woman's hand picking up a smartphone from the wooden kitchen table, screen glowing blank, morning window light from the left, a mug of tea out of focus, light 35mm grain, muted warm grade, 50mm, f/2.
```
**Motion:** `Her hand gently lifts the phone towards her, the camera follows slightly.`

### Shot 3: `OFF_s3_smile_2033` (reading Sam's messages)
**Still:**
```
The woman sitting at her sunny kitchen table holding her phone, reading it, a soft smile, eyes a little glassy with happiness, morning window light from the left with a gentle rim light on her hair, light 35mm grain, muted warm grade, 85mm, f/2.
```
**Motion:** `Slow push in on her face, her smile grows, she presses her hand to her chest.`

### Shot 4: `OFF_s4_typing_2026` (eight years earlier, nervous)
**Still:** (same reference)
```
The same woman about eight years younger, hair darker with a little grey, at the same kitchen table in the evening, typing on her phone, a little nervous, biting her lip, warm lamp light from the right, the window dark behind her, a cup of tea, light 35mm grain, muted grade, 50mm, f/2.
```
**Motion:** `Static camera, she types slowly, hesitates, takes a breath, then presses send.`

### Shot 5: `OFF_s5_relief_2026` (the reply arrives)
**Still:**
```
The same younger woman at the evening kitchen table looking down at her phone and breaking into a relieved smile, warm lamp light from the right with a soft rim light, light 35mm grain, muted grade, 85mm, f/2.
```
**Motion:** `Slow push in, her nervous face relaxes into a warm smile, she exhales.`

---

## 3. Check every clip before sending (full size, full playback)

- [ ] Same face in shots 2–5 (younger in 4–5, but clearly her)
- [ ] Hands look right: five fingers, holding the phone naturally
- [ ] **No text, letters, icons or logos on the phone screen**
- [ ] No warping or melting in the motion
- [ ] Warm, soft, real-looking; nothing over-sharp or plastic

If a clip fails, write down why (for example "extra finger in shot 2") and regenerate only that clip.

---

## 4. What to send me

The **5 video clips**, named as above (`OFF_s1_phone_2033` … `OFF_s5_relief_2026`). The stills are useful too.

## 5. How I'll put it together

| Time | Picture | Words / sound |
|---|---|---|
| 0–3s | Shot 1, then the phone screen insert `lock_2033_0` | phone buzz · "Messages from the future." |
| 3–9s | Shot 2 → insert with Sam's 3 messages popping in one by one | buzzes |
| 9–12s | Shot 3 (her smile) | soft piano |
| 12–15s | **Rewind**: shots play backwards with a whoosh, the date spins 2033 → 2026 | "But it all started with one message…" |
| 15–18s | Shot 4 (younger, typing, nervous) | quiet room tone |
| 18–21s | Insert `lock_2026` → shot 5 (relief) | soft chime |
| 21–25s | `end_card` | "Fostering doesn't end when they grow up. Start your enquiry. It carries no obligation." |

Optional voiceover on the end card (free voice now, or premium once ElevenLabs credits are back).
