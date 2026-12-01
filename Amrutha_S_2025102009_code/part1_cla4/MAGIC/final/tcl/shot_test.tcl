load BLK_DFF
wm geometry . 1800x900+0+0
update
after 500
update
select top cell
expand
select clear
view
update
after 1500
update
set id [winfo id .]
puts "WINID $id"
catch {exec import -window $id screenshots/test_dff.png} msg
puts "IMPORT: $msg"
quit -noprompt
