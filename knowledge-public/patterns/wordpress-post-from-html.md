# WordPress Post Publishing — From Standalone HTML File

**Created:** 2026-04-19
**Source:** blog publishing session

---

## Problem

WP-CLI not installed on XAMPP localhost. Need to publish full-CSS standalone HTML articles as WordPress posts without losing styling.

## Solution: PHP Bootstrap Script

Create a temporary PHP script at `C:\xampp\htdocs\create-post.php`, execute via XAMPP's PHP, delete immediately after.

```php
<?php
require_once __DIR__ . '/wp-load.php';
wp_set_current_user(1); // admin

// Remove kses filter — otherwise <style> tags are stripped on save
remove_filter('content_save_pre', 'wp_filter_post_kses');
remove_filter('content_filtered_save_pre', 'wp_filter_post_kses');

function extract_post_content(string $file): string {
    $html = file_get_contents($file);
    preg_match('/<style>(.*?)<\/style>/s', $html, $sm);
    $style = isset($sm[1]) ? '<style>' . $sm[1] . '</style>' . "\n" : '';
    preg_match('/<body[^>]*>(.*?)<\/body>/s', $html, $bm);
    $body = isset($bm[1]) ? trim($bm[1]) : '';
    return $style . $body;
}

$id = wp_insert_post([
    'post_title'     => 'Your Title',
    'post_name'      => 'your-slug',
    'post_content'   => extract_post_content('C:/path/to/file.html'),
    'post_excerpt'   => 'Short description.',
    'post_status'    => 'publish',
    'post_author'    => 1,
    'post_type'      => 'post',
    'comment_status' => 'closed',
], true);

echo is_wp_error($id) ? $id->get_error_message() : "OK: " . get_permalink($id);
```

```bash
/c/xampp/php/php.exe create-post.php
rm /c/xampp/htdocs/create-post.php
```

## Key Points

- **kses filter removal is mandatory** — `wp_filter_post_kses` strips `<style>` tags. Remove both `content_save_pre` and `content_filtered_save_pre` hooks.
- **Direct DB insert bypasses sanitization** — content is stored and rendered as-is; frontend `the_content` filter does not re-run kses.
- **Use `wp_update_post` for re-runs** — check `get_page_by_path($slug, OBJECT, 'post')` first to avoid duplicate posts.
- **Script cleanup** — always delete the script immediately after execution. It exposes admin-level DB access.
- **Multilingual**: run once per language file; use separate slugs (`my-post-nl`, `my-post-en`).

## Local XAMPP setup

- Admin user: ID=1
- Path: `C:\xampp\htdocs\`

## Image Sourcing Strategy for HTML Articles

### Free / clearly licensed
- **Wikimedia Commons** — search by person name + "commons.wikimedia.org". Prefer PD or CC BY 2.0/4.0.
- **Portrait strips**: `object-position: top` to show faces; `height: 280px` is a good strip height.

## CSS Gotchas

- `max-height` + `object-fit: cover` **clips images** — use `height: auto` when you want the full image visible.
- Portrait card images: `height: 210px; object-fit: cover; object-position: top center` shows faces correctly.
- Portrait strip: `height: 280px` with `object-position: top` per image.
- For anonymous/protected persons: use inline SVG silhouette div with `background: linear-gradient(145deg, #060e18, #0e1a26)`.
