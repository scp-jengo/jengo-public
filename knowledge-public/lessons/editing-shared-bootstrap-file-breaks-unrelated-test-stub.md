---
title: Editing a shared bootstrap file can break an unrelated test's hand-rolled stub
type: lesson
tags: [engineering, review, process]
---

# Editing a shared bootstrap file can break an unrelated test's hand-rolled stub

A change added table-cleanup statements using `{$wpdb->prefix}` to a plugin's `uninstall.php`. Syntax lint was clean and the new feature's own test passed. Running the full existing suite revealed a regression in an unrelated test that boots `uninstall.php` in a subprocess against a fake `$wpdb`. The fake defined only two properties because the file had never referenced `->prefix` before; the new line triggered an "undefined property" warning that polluted the JSON the test parses. The edit also changed two counts the test hard-codes (options deleted, number of queries).

Rule: when editing a file that other tests load, boot or stub, run the full suite and expect to update stubs and hard-coded counts. Passing the new feature's test alone says nothing about tests that treat the edited file as a black box.
