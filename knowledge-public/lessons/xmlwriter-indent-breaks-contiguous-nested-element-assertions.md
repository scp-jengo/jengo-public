---
title: XmlWriter with Indent=true inserts whitespace between nested elements, breaking contiguous-substring assertions
type: lesson
tags: [engineering, review, process]
---

# XmlWriter with Indent=true inserts whitespace between nested elements, breaking contiguous-substring assertions

With `XmlWriterSettings.Indent = true`, .NET's `XmlWriter` puts a newline and indentation between a parent start tag and a child element start tag, but not between a start tag and text content written with `WriteElementString`. So `<loc>text</loc>` stays on one line, while `<image:image><image:loc>...</image:loc></image:image>` does not. A test asserting the nested form as one contiguous string fails on correct output the first time one element wraps another.

Assert on parsed XML (XDocument, XPath) instead of substrings, or normalise whitespace. This is a test-writing trap, not a production bug, and recurs with any indenting writer.
