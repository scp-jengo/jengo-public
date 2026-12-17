---
title: Extracting shared code breaks standalone tests that require the original file by hand
type: lesson
tags: [engineering, review, process]
---

# Extracting shared code breaks standalone tests that require the original file by hand

A PHP plugin's tests are standalone scripts, each with its own hand-picked list of `require_once` calls, not booting the plugin's real include chain. A private method was extracted from one class into a new shared helper class. Every test that includes the original class file, not only the test written for it, then failed with "Class not found" the moment the method was invoked. `php -l` does not catch this, because the missing class only matters at runtime.

Three further tests instantiated the original class for unrelated assertions and transitively called the extracted method.

Before refactoring, grep the tests directory for every file that requires the class being changed, update their include lists, and run the whole suite, not only the test for the feature. The same applies to any language where tests assemble their own dependency list.
