<?php
// Blocksy Child — 站点级钩子写在这里，进 Git 版本管理，替代 Code Snippets 常驻插件。
// 只放主题/本站专属逻辑；通用逻辑不要往这里堆。
add_action('wp_enqueue_scripts', function () {
    wp_enqueue_style('blocksy-child', get_stylesheet_uri(), ['blocksy-stylesheet'], '1.0.0');
});
