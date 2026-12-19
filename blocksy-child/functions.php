<?php
// Blocksy Child — 舰队标准子主题种子（2026-12-19 更新至现行基线）。
// 站点级钩子写在这里，进 Git 版本管理，替代 Code Snippets 常驻插件。
// 只放通用逻辑；本站专属文案/样式进本站自己的子主题仓库。
//
// 基线要点（2026-12-13 定版）：
// - 表单/询盘只走 WP Inquiry Chatbot，不再用 CF7+Flamingo（已退役）。
// - GA4 只走本站的 GTM 容器：容器 ID 存在选项 fork_gtm_container 里
//   （wp option set fork_gtm_container GTM-XXXXXXX），没设就不加载，
//   绝不在这里硬编码别站的容器 ID。digitpodium 重建漏接线就是教训。
// - 点击桥用事件委托（JS 后渲染的按钮也能绑上），补 tel:。

add_action( 'wp_enqueue_scripts', function () {
	$ver = file_exists( get_stylesheet_directory() . '/style.css' )
		? filemtime( get_stylesheet_directory() . '/style.css' )
		: '1.1.0';
	wp_enqueue_style( 'blocksy-child', get_stylesheet_uri(), array( 'blocksy-stylesheet' ), $ver );
} );

/**
 * GTM 容器加载器：读选项 fork_gtm_container，没设就不加载。
 * 管理员不加载（与各站现行做法一致，避免管理操作进统计）。
 */
function fork_gtm_loader() {
	if ( current_user_can( 'manage_options' ) ) {
		return;
	}
	$container = sanitize_text_field( (string) get_option( 'fork_gtm_container', '' ) );
	if ( ! preg_match( '/^GTM-[A-Z0-9]+$/', $container ) ) {
		return;
	}
	?>
<!-- Google Tag Manager -->
<script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);})(window,document,'script','dataLayer','<?php echo esc_js( $container ); ?>');</script>
<!-- End Google Tag Manager -->
	<?php
}
add_action( 'wp_head', 'fork_gtm_loader', 0 );

function fork_gtm_loader_noscript() {
	if ( current_user_can( 'manage_options' ) ) {
		return;
	}
	$container = sanitize_text_field( (string) get_option( 'fork_gtm_container', '' ) );
	if ( ! preg_match( '/^GTM-[A-Z0-9]+$/', $container ) ) {
		return;
	}
	?>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=<?php echo esc_attr( $container ); ?>" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<!-- End Google Tag Manager (noscript) -->
	<?php
}
add_action( 'wp_body_open', 'fork_gtm_loader_noscript', 0 );

/**
 * GA4 点击桥：WhatsApp / 邮件 / 电话点击推 dataLayer generate_lead。
 * 用事件委托，JS 后渲染的按钮（Click to Chat、chatbot 卡片）也能绑上；
 * 直接 querySelectorAll 只绑得上初始 HTML 里的链接（2026-12-19 教训）。
 * 表单提交本身由 chatbot 推 generate_lead，这里不重复推，避免 double count。
 */
function fork_ga4_click_bridge() {
	?>
<script>
document.addEventListener('click', function (e) {
	var el = e.target.closest('a[href*="wa.me"], a[href*="whatsapp.com"], a[href*="api.whatsapp.com"], a[href^="mailto:"], a[href^="tel:"]');
	if (!el) {
		return;
	}
	var href = el.getAttribute('href') || '';
	var type = href.indexOf('mailto:') === 0 ? 'email_click' : (href.indexOf('tel:') === 0 ? 'phone_click' : 'whatsapp');
	window.dataLayer = window.dataLayer || [];
	window.dataLayer.push({
		event: 'generate_lead',
		lead_type: type,
		link_url: href,
		page_location: window.location.href
	});
});
</script>
	<?php
}
add_action( 'wp_head', 'fork_ga4_click_bridge', 99 );

/**
 * chatbot 表单经子主题钩子渲染时（如产品页 RFQ 盒子里的 [wpi_form]），
 * form.js 与 nonce 默认不加载，表单只剩 HTML、提交无反应。
 * 产品页强制加载，与各已切站做法一致。
 */
add_filter( 'dmcore_form_enqueue_assets', function ( $needed ) {
	if ( function_exists( 'is_product' ) && is_product() ) {
		return true;
	}
	return $needed;
} );
