# Aakara handover — email to Sakshi (she coordinates with Aakara)

Draft, 30 Nov 2026. Two parts: the internal note to Sakshi, then a ready-to-send
message she can forward straight to Aakara. Dates and owners are my assumptions —
change them.

---

# PART 1 — the internal email

**Subject:** Aakara wind-down — can you run the handover?

Hi Sakshi,

We're ending our arrangement with Aakara this month. It's amicable and mutual —
nothing has gone wrong, and I'd like the handover to feel that way from our side.

Could you own the coordination with them? You've had the day-to-day relationship,
so it'll be a much easier conversation coming from you than from me. I've put a
note at the bottom you can forward to them as-is, or reword however you like.

## The part you don't need to worry about

Everything they've delivered is already copied into our own Google Drive — 805
files, checked one by one this morning, nothing missing. June through November:
carousels, reels, stories, brand assets.

So there's no scramble and nothing at risk. Please don't spend time re-downloading
or backing anything up. It's done.

## What we're actually missing

The finished work is safe. What we don't have is anything **editable**.

Of what they've delivered, 668 files are finished exports and only **8 are layered
source files**. In practice that means if we want to fix a typo on a carousel or
re-cut a reel next month, we can't — we'd rebuild it from scratch.

That's the main thing to collect, and it's why this is worth doing properly while
the relationship is still warm.

## What I'd like you to get from them

The forwardable list is below, but the seven things are:

1. **Editable source files** for everything — layered PSD/AI for carousels, stories
   and statics; After Effects or Premiere projects for reels and animations.
2. **Fonts, and whose licence they are.** Source files open wrong without them, and
   if the licence is in Aakara's name we need to know now, not in March.
3. **Licences for bought assets** — stock photos, footage, music — and whether they
   transfer to us.
4. **The monthly planning decks** ("IFM Creatives_<Month>") — confirm they sit in an
   account we own.
5. **Anything undelivered** — December work in progress, and any raw footage or
   photos they shot that never made it into the delivery folder. Unused takes are
   often the most valuable thing we don't have.
6. **Confirmation the Brand Assets folder is current and complete**, logo source
   files included, not just exports.
7. **Anything in an account in their name** — a shared Canva or Figma workspace, a
   scheduler, Meta Business access. Those need transferring, not sharing, and it's
   far easier while everyone is still talking.

## Timing

The month ends today, so please ask for a short handover window rather than making
it sound like a deadline — up to the end of next week feels fair. Say that to them
explicitly so it doesn't read as a demand on the way out.

## Two things to leave to me

**Don't remove their Drive access.** Aakara has edit access to two of our folders
(Content Library and Certificates). I'll take that off once you confirm the
handover is done — if we pull it early they can't deliver the files we've just
asked for.

**A separate thing, unrelated to Aakara:** three of our folders are currently set
so anyone with the link can edit them, including Certificates, which has children's
names and faces in it. I'm fixing that this week. Flagging it only so you're not
surprised if a link you've shared stops working — send anyone affected to me and
I'll give them proper access.

## What changes for you from December

- The twice-weekly content scan keeps running as it does now. It'll just stop
  finding new Aakara folders.
- Everything they've made stays in the Content Hub. Nothing disappears from the
  Library.
- Open question is who makes content from January. Separate conversation — happy to
  put options together.

Shout if you'd rather talk it through than do it over email.

[your name]

---

# PART 2 — the note Sakshi can forward to Aakara

**Subject:** Wrapping up — a few things to close out

Hi [name],

As we wrap up our work together, thank you for everything over the last six months
— the carousels and reels have been a big part of how IFM has looked this year.

Before we close things out, could you help us gather a few bits? None of it is
urgent and there's no rush — any time up to the end of next week is completely fine.

1. **Working files** — the layered PSD/AI files for the carousels, stories and
   statics, and the After Effects or Premiere projects for the reels. If you can
   drop them into the existing folder structure (month → format → topic) that would
   be perfect.

2. **Fonts** — which fonts were used across our work, and whether the licences are
   held by you or by us. If they're yours, no problem at all, we'll buy our own —
   we just need to know which.

3. **Any stock you bought for us** — photos, footage or music — and whether those
   licences can transfer to us.

4. **The monthly planning decks** — could you confirm the "IFM Creatives" Slides
   sit in an account we own, and share copies if not?

5. **Anything still in progress**, plus any raw footage or photos you shot for us
   that didn't make it into the delivery folder. Even unused takes are useful to us.

6. **Brand Assets** — just a confirmation that the folder has the current, complete
   kit including logo source files.

7. **Shared accounts** — if there's a Canva or Figma workspace, a scheduling tool,
   or any Meta access set up in your name for us, let us know so we can move it
   over properly.

Your access to our Drive folders will stay exactly as it is until you've confirmed
you're done, so there's no time pressure from that side.

Thank you again — it's been a genuinely good run, and we'd happily recommend you.

Best,
Sakshi

---

## Notes for you only — not for either email

- **203 Content Hub rows link into Aakara's own Drive folders.** When they unshare,
  "Open in Drive" breaks on all 203. I can repoint them at our mirror copies. Worth
  doing before access ends rather than after — say go and I'll run it.
- Their delivery folder is owned by `aakaradesignstudios@gmail.com`; we only ever
  had view access. That's exactly why the mirror matters.
- I kept "8 source files out of 676" out of the Aakara-facing note on purpose — it
  reads as an accusation. Internally it's the reason for the ask; externally
  "could you send the working files" does the same job without the edge.
- The claim that nothing is missing is verified, not assumed: `rclone check
  --one-way` against their live tree this morning returned 805 matching files, 0
  differences. One file (`November/Brand awareness/Cover.png`) was missing when I
  started and I copied it across before re-checking.
