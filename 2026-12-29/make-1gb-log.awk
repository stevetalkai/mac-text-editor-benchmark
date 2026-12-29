# Use LC_ALL=C awk -f make-1gb-log.awk > checkout-1gb.log in a new folder.
# Each record is 99 ASCII bytes plus one LF. Synthetic data only.
BEGIN {
    event[0] = "[INFO]  checkout    Order received"
    event[1] = "[DEBUG] stock       Inventory checked"
    event[2] = "[INFO]  payments    Authorization requested"
    event[3] = "[WARN]  gateway     Slow response after 1800 ms"
    event[4] = "[ERROR] payments    Timeout, status 504"
    event[5] = "[INFO]  retry       Scheduled retry in 250 ms"
    event[6] = "[DEBUG] payments    Reusing request key"
    event[7] = "[INFO]  payments    Retry succeeded, status 200"
    event[8] = "[INFO]  checkout    Order saved"
    event[9] = "[INFO]  checkout    Receipt queued"
    for (i = 0; i < 10000000; i++) {
        step = i % 10
        order = int(i / 10) + 1
        msg = (i == 9999999 ? "[INFO]  checkout    Receipt queued END-1GB-OK" : event[step])
        printf "%-99s\n", sprintf("2026-12-01 %02d:%02d:%02d.%03d  order=%07d  %s", int(i / 3600000), int(i / 60000) % 60, int(i / 1000) % 60, i % 1000, order, msg)
    }
}
