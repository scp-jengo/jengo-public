# React — non-obvious rules

- **A missing `useEffect`/`useMemo`/`useCallback` dependency is a real bug, not a lint nag** —
  it's a stale closure that keeps referencing the value from whichever render first created the
  callback. CI treats `exhaustive-deps` violations as an error for this reason; don't silence it
  with `eslint-disable-next-line` without actually reasoning about whether the closure can go stale.
- **Effects that fetch data need to handle the async race on unmount/prop-change**, or a slow
  response can call `setState` on a component that already unmounted or moved on to different
  props (state gets applied to the wrong render). Use an `AbortController` in the cleanup
  function, or a boolean "cancelled" flag captured in the effect's closure.
- **State updates that depend on the previous value must use the functional updater form**
  (`setX(prev => prev + 1)`), not `setX(x + 1)`, inside any callback or effect where multiple
  updates can be scheduled from stale closures before a re-render — otherwise updates can be
  silently dropped or double-applied.
- **Array index as `key` breaks identity across reordering/filtering** — when the list changes
  order or an item is removed, React matches by key, so index-based keys cause state (focus,
  input values, animation) to attach to the wrong row. Use a stable, data-derived identity.
- **A new object/array literal passed as a Context value re-renders every consumer on every
  render of the provider**, even when the actual data hasn't changed, because it's a new
  reference each time — memoize the value with `useMemo` if the provider re-renders often.
- **Refs don't trigger re-renders.** Mutating `ref.current` to track something the UI needs to
  reflect will silently fail to update the screen — that's what `useState`/`useReducer` are for;
  refs are for values the render logic doesn't need to react to.
- **Don't duplicate derived state into `useState`.** A value computed entirely from props/other
  state (a filtered list, a formatted string) that's stored in its own `useState` will drift out
  of sync with its source the moment the source changes without a matching effect — compute it
  during render instead.
