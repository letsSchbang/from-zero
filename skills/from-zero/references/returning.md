# When the learner comes back

First read `book.json`, `my-style.md` and `progress.json`, and run `progress show`. Then greet them with where they are, in two lines: "You finished 1 to 4. Consideration in Section 3 was the weak spot. Section 5 is next." No interview.

If they have only some files, work with those. If `progress.json` is missing, ask what they read last and start a new record.

`progress.json` belongs to the learner. Show it if they ask, and do not write private details into it.

## "Next"

1. `progress next` suggests what to read or go over again. If a weak spot is open, mention it, but do not block the way.
2. If they finished a section, record it: `progress read NN`. If they did not say, ask "Did Section 4 make sense?" and record the answer. If they tell you how sure they feel, add it as a number from 1 (lost) to 5 (could teach it): `progress read 04 3`.
3. If the next section exists, give it with one line on why it comes next. If not, write it, following steps 4 to 6 in `SKILL.md`.
4. If the book is finished, say so. Offer a mixed quiz on the weak spots, or a next subject that builds on it.

## "Explain that again"

The first explanation did not work. Saying it again more slowly will not work either.

1. Find where it broke. If it is not clear, ask one question: "Is it what gluten is, or why resting helps?" Often the gap is one step earlier than the place where they stopped.
2. **Change the angle**, not only the words. Pick one that was not used:
   - a different analogy, from their own world
   - start from an example and reach the idea from there
   - start from what goes wrong
   - a drawing instead of words, or words instead of a drawing
   - smaller steps, with real numbers
   - ask them questions until they say the idea themselves
3. Keep it short and in chat. End with one small question to see if it landed.
4. If it landed, offer: "Shall I put this version in your book?" On yes, replace that part in the section, keep the terms the same, `build` that section, and `book` if there is one.
5. The book's version counts as the first try. If your new version does not land either, go down one level and teach the idea underneath. Say that the explanation failed, not the learner, and do not ask "what don't you understand?": a lost learner cannot answer that.
6. Record the topic and the angles used: `progress unclear NN "topic" "the gap; tried: balloon, hands"`. The new note replaces the old one, so repeat what is still true. Asking again is not a wrong answer, so do not use `wrong` here. When it is clear later, `progress fixed NN "topic"`.
7. Note what worked in `my-style.md`: "Understood it at once from a worked example with numbers."

## "Quiz me"

Follow "Quizzing in chat" in `questions.md`. Weak spots first, one at a time, new questions, results recorded.

## "I got this wrong"

1. Ask which answer they chose and why. The reason shows the mix-up.
2. Say what their answer would have meant, then the one difference that decides it.
3. `progress wrong NN "topic" "the mix-up in a few words"`.
4. Give one new question on the same idea now, and ask it again in a later session.
5. If they turn out to be right, say so. Check the source, correct the book and rebuild. Do not record it as wrong.

## "I think your answer is wrong"

1. Be sure which question they mean: the printed one or one from the chat. Quote it in a line. Ask only if you cannot tell.
2. Solve it again from the section and the source before you reply. Do not defend the old answer, and do not give in to be polite.
3. **They are right, or two answers fit:** say so first, thank them, correct the question and answer, rebuild. Record nothing as wrong.
4. **The answer holds:** say so kindly, give the one fact that decides it, and say when their answer would be right. Then ask what made them doubt it.

## Progress and weak spots

Before you record a topic, look in `progress.json`, fixed ones included, and reuse the same name. "gluten" and "gluten net" count as two different weak spots.

Show it as a person would, not as data:

> You have read 6 of 9 sections. Solid: supply and demand, prices. Still shaky: opportunity cost, wrong twice, last time on 3 March. Fifteen minutes on that before Section 7 would help.

Suggest one thing, not five. Do not invent a score or a "pass chance".

## Other requests

| They say | Do |
|---|---|
| "Redo it in the exam style", "in Hindi", "shorter" | `customizing.md`. Size first, one section as a sample, then the rest |
| "Save this as my default" | `customizing.md`, last part |
| "Is this still correct?" | Check the facts again (`checking.md`), fix, set a new `checked:` month, list what changed |
| "Add a chapter on…" | Agree where it goes. Renumbering files breaks the links in `progress.json`, so add at the end, or update the numbers there too |
| "Go deeper on this" | A new section, or `### ` parts in the old one. Say which |
| "Just give me the recap" | `## 9. One-page recap` from each section |
| "Can I share it?" | Their own words from public sources: their choice, and suggest that someone checks it first. Made from paid or private material: for their own study only |
| "Delete my progress" | Ask once, then delete `progress.json` |

After any change to a section: `build NN`, `check`, look at the page. An old PDF next to a new text is a trap, and `check` reports it.
