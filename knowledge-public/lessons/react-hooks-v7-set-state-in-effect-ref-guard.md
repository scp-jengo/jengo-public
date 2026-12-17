---
title: eslint-plugin-react-hooks v7 set-state-in-effect: use a ref guard, not useEffectEvent
type: lesson
tags: [engineering, review, process]
---

# eslint-plugin-react-hooks v7 set-state-in-effect: use a ref guard, not useEffectEvent

A task spec said to use React's `useEffectEvent` to silence the v7 `react-hooks/set-state-in-effect` rule. In practice the rule's compiler-based analysis follows `setState` calls through `useEffectEvent` callbacks and still flags them.

What works is ref-derived control flow: if the path to the `setState` is gated on a `useRef` value, the rule allows it.

```ts
const startedRef = useRef(false);
useEffect(() => {
  if (startedRef.current) return;
  startedRef.current = true;
  void refresh();
}, [refresh]);
```

This also protects against StrictMode's intentional mount-unmount-mount double invoke. A test that renders inside `<StrictMode>` and asserts the API was called the expected number of times (not doubled) proves the effect ran once.

When a spec prescribes a specific API, CI fails when it is applied literally, and a working alternative exists: take the alternative and document the deviation and its technical reason in the PR, so reviewers can verify against CI.
