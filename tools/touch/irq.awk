# Two /proc/interrupts snapshots, prefixed by "sample 1" and "sample 2".
# Match the mailbox action names, never Linux virtual IRQ numbers.
$1 == "sample" { s=$2; next }
$1 ~ /^CPU[0-9]+$/ { header[s]=$1; for(j=2;j<=NF;j++) header[s]=header[s] "," $j; cpus[s]=NF; next }
s && $1 ~ /^[0-9]+:$/ && cpus[s] {
    if ($0 !~ /(^|[ ,[:space:]])23e408000\.mbox-(recv|send)([,[:space:]]|$)/) next
    which=($0 ~ /23e408000\.mbox-recv/) ? "recv" : "send"
    total=0
    for(i=2;i<=cpus[s]+1;i++) {
        if($i !~ /^[0-9]+$/) next
        total+=$i
    }
    seen[s,which]++
    counts[s,which]=total
}
function report(id, a,b) {
    a=counts[1,id]; b=counts[2,id]
    if(seen[1,id]!=1 || seen[2,id]!=1 || header[1]!=header[2] || b<a)
        print id, "IRQ_UNAVAILABLE"
    else printf "%s IRQ_DELTA %.0f\n",id,b-a
}
END {report("recv"); report("send")}
