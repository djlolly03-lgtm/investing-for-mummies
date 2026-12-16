"""Runs the effects skill's fx.py with IFM wording (handle, article words, pill colour) without editing the skill."""
import os, sys
P = os.path.expanduser('~/.claude/skills/effects/scripts/fx.py')
src = open(P).read()
src = src.replace('@vibha.in.progress', '@investingformummies').replace('(217, 119, 87, 245)', '(28, 58, 99, 245)')
src = src.replace("('one clip went in and every cut came back before lunch while editors once spent whole weeks rebuilding the same '",
                  "('india and america sign a landmark trade deal as tariffs fall and exporters cheer while markets rally on the news '")
src = src.replace("'timeline by hand early users called it unsettling then impossible to ignore the dead air was gone the captions '",
                  "'ministers call it historic a big win for both sides say officials as textile stocks jump and cotton prices move '")
src = src.replace("'matched and the colour finally looked like the room it was shot in nobody opened an editing app all week').split()",
                  "'analysts expect more orders for garment makers but farmers ask what it means for them experts weigh in').split()")
sys.argv[0] = P; sys.path.insert(0, os.path.dirname(P))
exec(compile(src, P, 'exec'), {'__name__': '__main__', '__file__': P})
