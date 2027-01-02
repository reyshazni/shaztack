# Kubernetes alerts

What to read for each kind of alert. All commands only read. Take `$NS`, `$POD`, `$DEPLOY` and `$NODE` from the labels. The card of the cluster gives `$CTX` and the way to reach it.

For each possible cause, keep the command, the line that decides, and the result: confirmed, disproved or not tested. If you have no access, give the user the commands.

## Each alert

```sh
kubectl --context $CTX -n $NS get pod $POD -o wide
kubectl --context $CTX -n $NS describe pod $POD
kubectl --context $CTX -n $NS get events --sort-by=.lastTimestamp | tail -50
kubectl --context $CTX -n $NS rollout history deploy/$DEPLOY
kubectl --context $CTX -n $NS get rs -o wide --sort-by=.metadata.creationTimestamp | tail
```

Read only the ReplicaSets of `$DEPLOY`: the age of the newest one tells when the last new version came. A rollback uses an old one again, so look for `ScalingReplicaSet` in the events too. A deploy just before the alert is the first cause to test. If the pod is gone, use the log store and the metrics.

## CrashLoopBackOff

Possible causes: a bad deploy or configuration, out of memory, a dependency that is away at the start, a failing probe, a missing secret or volume.

```sh
kubectl --context $CTX -n $NS get pod $POD -o json |
  jq '.status | (.initContainerStatuses // []) + .containerStatuses | .[] | {name, restartCount, last: .lastState.terminated}'
kubectl --context $CTX -n $NS logs $POD -c <name of the one that restarted> --previous --tail=200
```

| Exit code | It means |
|---|---|
| 1 | Error of the application. Read its log |
| 126, 127 | The command cannot run, or is not there |
| 137 | Killed: out of memory, or it did not stop in time, for example after a failed liveness probe |
| 139 | Segmentation fault |
| 143 | Asked to stop (SIGTERM) |

A failing probe stands in the events as `Unhealthy`.

## OOMKilled

```sh
kubectl --context $CTX -n $NS top pod $POD --containers
kubectl --context $CTX -n $NS get pod $POD -o json | jq '.spec.containers[] | {name, resources}'
```

Compare the working set with the limit over time. A step at a deploy means code or a larger model. A slow climb means a leak or a cache without a limit. Compare the size of the loaded model or data with the limit too.

## ImagePullBackOff

```sh
kubectl --context $CTX -n $NS get events --field-selector involvedObject.name=$POD | grep -i pull
kubectl --context $CTX -n $NS get pod $POD -o jsonpath='{.spec.imagePullSecrets}'
```

The event names the reason: the tag does not exist, the login is old, the registry limits the rate, or the cluster cannot reach it.

## Node pressure, Pending, Evicted

```sh
kubectl --context $CTX get nodes -o wide
kubectl --context $CTX describe node $NODE
kubectl --context $CTX -n $NS get pod $POD -o jsonpath='{.status.conditions}'
kubectl --context $CTX get events -A --field-selector reason=FailedScheduling --sort-by=.lastTimestamp | tail -20
```

Possible causes: no node fits the requests, a taint or an affinity, no free GPU, an eviction because of disk or memory, or a cluster autoscaler at its maximum.

## High latency or errors

First the numbers for the math, then dashboards:

```sh
kubectl --context $CTX -n $NS get deploy $DEPLOY -o json |
  jq '.spec.replicas, (.spec.template.spec.containers[] | {name, resources, env: [.env[]?.name]})'
kubectl --context $CTX -n $NS get hpa
```

Also read the autoscaler that this service uses, such as a Knative service or a `ScaledObject`. Print only the values of `env` that you need, because others can be secrets. Then go on with [latency](latency.md).
