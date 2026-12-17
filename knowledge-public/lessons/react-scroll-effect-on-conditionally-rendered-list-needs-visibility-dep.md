---
title: Scroll-to-bottom effect on a conditionally rendered list must depend on the visibility state too
type: lesson
tags: [engineering, review, process]
---

# Scroll-to-bottom effect on a conditionally rendered list must depend on the visibility state too

A `useEffect` that scrolls a list ref to the bottom and depends only on the data array covers "initial load" and "data changed", but misses "the node was unmounted and remounted while the data did not change".

In a tabbed detail view (`tab === 'comments' && <ul ref={listRef}>`), switching away unmounts the list and switching back mounts a fresh node at scroll position zero. The data never changed, so an effect keyed on `[comments]` never re-fires.

Fix: add the tab/visibility variable to the dependency array (`[comments, tab]`) and guard on `listRef.current` being non-null.

Takeaway: when reviewing any "scroll to position X on load" effect inside a tab, toggle or other conditional render, check whether the target element unmounts, and if so put the toggle state in the dependencies. A manual test that includes "switch tab away and back" catches this; a plain code read of the data dependency does not.
