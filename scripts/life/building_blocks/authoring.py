"""Pure authoring helpers for the new course. Never imports the bonus builders."""


def V(id, lemma, en, stem, note=''):
    return dict(id=id, lemma=lemma, en=en, stem=stem, note=note)


def W(id, ko, en, note=''):
    return dict(id=id, ko=ko, en=en, note=note)


def R(id, ko, en, task, verb='', pattern='', note='', parts=None):
    return dict(id=id, ko=ko, en=en, task=task, verb=verb, pattern=pattern,
                note=note, parts=parts or [])


def Q(prompt, answer):
    return dict(prompt=prompt, answer=answer)


def B(id, title, coaching, models, builds, debrief, questions=None):
    """coaching/debrief may mix English and Korean; compiler separates languages.

    models: two or three demonstrated sentence IDs.
    builds: 4-6 distinct sentence IDs to construct after the explanation.
    """
    return dict(id=id, title=title, coaching=coaching, models=models,
                builds=builds, debrief=debrief, questions=questions or [])


def T(id, verb, answer, coaching, prompt, pattern=None, form=None, base=None):
    """New verb-pattern combination: hear its lemma, then attempt before model.

    The answer's entire conjugated verb must not occur in earlier Korean audio.
    coaching may include a pronounceable joining-form cue, but never the complete target form. The compiler supplies lemma and stem separately.
    pattern can name an earlier pattern for a noun-focused lesson.
    """
    result = dict(id=id, verb=verb, answer=answer, coaching=coaching,
                  prompt=prompt, pattern=pattern, form=form)
    if base is not None:
        result['base'] = base
    return result


def L(heard, answer, situation):
    return dict(heard=heard, answer=answer, situation=situation)


def D(title, context, turns):
    """An even number of reference IDs, partner first, learner second."""
    return dict(title=title, context=context, turns=turns)


def U(number, title, outcome, pattern_id, pattern, prerequisites, verbs, words,
      refs, blocks, transfers, listening, dialogues, mixed, recall, takeaway,
      cautions=None):
    return dict(number=number, id=f'bb-{number:02}', title=title, outcome=outcome,
                patternId=pattern_id, pattern=pattern, prerequisites=prerequisites,
                verbs=verbs, words=words, refs=refs, blocks=blocks,
                transfers=transfers, listening=listening, dialogues=dialogues,
                mixed=mixed, recall=recall, takeaway=takeaway, cautions=cautions or [])


def RR(pattern, text):
    result=[]
    for line in text.strip().splitlines():
        if not line.strip(): continue
        fields=line.strip().split('|')
        id,ko,en,task,*tail=fields
        result.append(R(id,ko,en,task,verb=tail[0] if tail else '',pattern=pattern))
    return result


def LL(text):
    return [L(*line.strip().split('|')) for line in text.strip().splitlines() if line.strip()]
