from pyex import *

winname("PyExtend demo")
winsize(400, 400)
winicon("icon.png")

with page("intro"):
    winpic("icon.png")
    winprint("Hello! This is a demo file for PyExtend.", color="white")
    button("next", lambda: showpage("tut"))

with page("tut"):
    winprint("Welcome to the PyExtend tutorial!", color="white")
    button("show a tiny tip", lambda: winmessage("tiny tip,use - from pyex import * - for easiest use"))
    button('next', lambda: showpage('music'))

with page('music'):
    winprint('you can play music/note with the Musicode module', color='white')
    button('play note', lambda: play('do'))
    button('next', lambda: showpage('demo'))

with page('demo'):
    winpic('icon.png')
    winname('install demo showcase')
    winprint('install PYEX(demo showcase)', color='white')
    wincheck('you agreed to install')
    button('install', lambda: winmessage('installed!'))
    button('next', lambda: showpage('end'))

with page('end'):
    winprint('this is end of demo,you can look inside this file to see how it works', color='white')
    winprint('thank you for using PYEX!', color='white')
    button('quit', windestroy)
showpage("intro")

dot()