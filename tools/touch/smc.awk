# One boot of dmesg or journalctl -k -o short-monotonic. No raw lines.
function mark(kind, detail, t) {
    t = "unknown"
    if (match($0, /\[[ ]*[0-9]+\.[0-9]+\]/)) t = substr($0,RSTART,RLENGTH)
    if (t!="unknown" && start!="" && stop!="") {
        stamp=substr(t,2,length(t)-2)+0
        if (stamp>=start && stamp<=stop) window[kind]++
    }
    if (++count[kind] > 1) return
    print t, kind, detail
}
BEGIN {
    key["724c4435"]="rLD5"; key["724c446e"]="rLDn"
    key["43484953"]="CHIS"; key["43483052"]="CH0R"
    key["4e544150"]="NTAP"; key["234b4559"]="#KEY"
    op["10"]="read"; op["11"]="write"; op["13"]="info"; op["20"]="rw"
}
/macsmc .*Command timed out/ {
    detail="unclassified"
    msg=tolower($0)
    sub(/^.*command timed out \((0x)?/,"",msg)
    sub(/\).*$/,"",msg)
    if (length(msg)==16 && msg ~ /^[0-9a-f]+$/) {
        k=substr(msg,1,8); o=substr(msg,15,2)
        if ((k in key) && (o in op)) detail=op[o] " " key[k]
    }
    mark("reply_timeout",detail)
}
/macsmc .*Failed to wake up SMC/ {mark("wake_error")}
/macsmc .*Timed out initializing SMC/ {mark("init_timeout")}
/macsmc .*Failed to start SMC endpoint/ {mark("endpoint_error")}
/macsmc .*RTKit: Device is crashed/ {mark("rtkit_crashed")}
/macsmc .*RTKit: Endpoint .*not running/ {mark("endpoint_down")}
/macsmc .*Received message for unknown endpoint/ {mark("unknown_endpoint")}
/macsmc .*Command timed out/ && detail ~ /rLD5|rLDn/ {mark("touch_rail_timeout",detail)}
/macsmc .*Failed to send command/ {mark("send_failure")}
/macsmc .*Command sequence mismatch/ {mark("sequence_error")}
/macsmc .*SMC crashed/ {mark("smc_crash")}
/macsmc .*Failed to get key count/ {mark("key_count_error")}
/macsmc-battery: .*status.*-110/ {mark("battery_timeout")}
/macsmc-ac: .*online.*-110/ {mark("ac_timeout")}
/J210 touch early module/ {mark("early_module_marker")}
/analog supply enable failed/ {mark("analog_failure")}
/LDO supply enable failed/ {mark("ldo_failure")}
END {
    if (NR==0) {print "EMPTY_LOG"; exit 2}
    n=0
    for (kind in count) {print "count",kind,count[kind]; n++}
    for (kind in window) print "window_count",kind,window[kind]
    if (!n) print "NO_MATCHING_LOG_LINES"
}
