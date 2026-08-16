Output demo.gif

Set Shell "zsh"
Set FontSize 17
Set Width 1080
Set Height 700
Set Padding 24
Set Theme "Dracula"
Set TypingSpeed 40ms

Hide
Type "source .venv/bin/activate && export PS1='➜ '"
Enter
Type "clear"
Enter
Show

Type "langgraph-checkpoint threads --db examples/demo.db 2>/dev/null"
Sleep 600ms
Enter
Sleep 1.5s

Type "langgraph-checkpoint show support-question-1 --db examples/demo.db 2>/dev/null"
Sleep 600ms
Enter
Sleep 1.5s

Type "langgraph-checkpoint diff support-question-1 --db examples/demo.db 2>/dev/null"
Sleep 600ms
Enter
Sleep 2.5s
