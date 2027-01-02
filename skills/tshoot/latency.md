# Fast alone, slow under load

Go from top to bottom, and stop when a step settles it.

## 1. What can it carry?

```
pod_rps     = workers_per_pod / seconds_per_request
fleet_rps   = pod_rps * replicas
utilization = offered_rps / fleet_rps
```

`workers_per_pod` is how many requests one pod really handles at the same time. For async code take its concurrency limit, not the number of processes. Take the time of one request while nothing else runs, with all its steps. If you have only a p50 at low load, use that.

| Utilization | It means |
|---|---|
| 0.8 and more | Full. Go to step 7 |
| 0.7 to 0.8 | Requests wait already, and the p99 shows it first. Probably full |
| Less | Go on |

## 2. How many are inside?

```
in_flight = arrival_rps * latency_seconds
```

This is Little's Law. If `in_flight` is more than `workers_per_pod * replicas`, requests wait, and the wait is the gap. It works the other way too: the measured concurrency divided by the arrival rate is the real mean latency.

## 3. Which resource is full?

Low CPU does not mean that there is room. Look at use, waiting and errors of each one:

| Resource | In use | Waiting |
|---|---|---|
| Workers | Busy of all | Length of the queue |
| Python GIL | One full core for each process | Latency grows with concurrency, CPU stays flat |
| Thread pool | Active threads | Queued tasks |
| Connection pool | Taken of all | Time to get a connection |
| Another service | Its p99 | Its 429 answers and timeouts |
| Disk | I/O wait | Read latency, length of the queue |
| GPU | Utilization | Length of the batch queue |

## 4. What does the autoscaler look at?

Read it, do not assume it.

- Knative KPA scales on concurrency or requests, not on CPU. More replicas at low CPU is correct.
- An HPA on CPU does not see full workers. A service can be full at 30% CPU and never scale.
- For KEDA, read the trigger in the `ScaledObject`.

Compare the lowest and highest number of replicas, the window and the delay with the start of the symptom. A scaler at its maximum is a finding.

## 5. Where is the time lost?

```
wait = latency_at_the_proxy - latency_in_the_app
```

Measure both, for each hop. Use means or the same requests, because percentiles cannot be subtracted. A large gap with a fast app is waiting in front of it, or the network between them.

Compare what is configured with what really runs: workers, concurrency limit of the proxy, size of the pool, and the CPU limit next to the cores that the process sees.

## 6. Too many threads?

```
ratio = workers * threads_per_worker / cpu_limit_cores
```

`threads_per_worker` is the largest of `OMP_NUM_THREADS`, `MKL_NUM_THREADS` and the threads of the library, such as torch. If they are not set, many libraries take one for each core of the node. Above 1, threads can fight for the CPU. Set them to 1, or fit the workers to the cores.

## 7. If it is full

Best first:

1. Make a request cheaper: batches, a cache, a smaller model, no blocking I/O.
2. Use the pod better: workers that fit the cores, async I/O, threads.
3. Repair the scaler: the right metric, a lower target, a higher maximum, a shorter window.
4. Add replicas or larger nodes. Last, because it costs money each month.

## 8. Prove the repair

Use the load that failed, or a replay of it. Name the load, the duration, and p99 and error rate before and after. One request per second proves nothing. A load test is a change, so ask first.
