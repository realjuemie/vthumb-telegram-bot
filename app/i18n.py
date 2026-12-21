"""Per-user copy for the Telegram bot and contact-sheet labels.

The phone's Telegram language only affects the slash menu (registered
separately). This catalog is the in-bot switch: replies, keyboards, and
the fixed labels drawn on the sheet. Default is Chinese so a missing
key does not change existing users.
"""

from __future__ import annotations

LANG_ZH = "zh"
LANG_EN = "en"
LANGS = (LANG_ZH, LANG_EN)
DEFAULT_LANG = LANG_ZH
LANG_LABELS = {
    LANG_ZH: "中文",
    LANG_EN: "English",
}

_STRINGS: dict[str, dict[str, str]] = {
    "cmd.start": {
        "zh": "开始使用并查看视频发送方式",
        "en": "Start and see how to send a video",
    },
    "cmd.help": {"zh": "查看使用说明", "en": "How to use this bot"},
    "cmd.status": {"zh": "查看缩略图设置和读取预算", "en": "Thumbnail settings and read budget"},
    "cmd.setting": {"zh": "选择每个用户独立的缩略图预设", "en": "Choose your own thumbnail preset"},
    "cmd.id": {"zh": "查看自己的 Telegram 用户 ID", "en": "Show your Telegram user ID"},
    "cmd.info": {"zh": "查看身份、用户组和次数", "en": "Identity, group, and credits"},
    "cmd.checkin": {"zh": "每日签到，获得 1 到 3 次签到次数", "en": "Daily check-in for 1 to 3 check-in credits"},
    "cmd.ad": {"zh": "看广告，获得系统赠送次数", "en": "Watch an ad for system-gift credits"},
    "cmd.merge": {"zh": "合并接下来 N 条媒体 (默认 2)，图片在前视频在后", "en": "Merge the next N media (default 2)"},
    "cmd.thumb": {"zh": "回复一条视频，生成缩略图", "en": "Reply to a video to make a sheet"},
    "cmd.add": {"zh": "管理员：添加授权用户", "en": "Admin: allow a user"},
    "cmd.del": {"zh": "管理员：删除授权用户", "en": "Admin: remove a user"},
    "cmd.users": {"zh": "管理员：查看授权用户", "en": "Admin: list allowed users"},
    "cmd.guest": {"zh": "管理员：开关非授权用户使用", "en": "Admin: toggle guest access"},
    "cmd.bonus": {"zh": "管理员：给游客增加系统赠送次数", "en": "Admin: add system-gift credits for guests"},
    "cmd.announce": {"zh": "管理员：预览并发布 Markdown 公告", "en": "Admin: preview and publish an announcement"},
    "cmd.group": {"zh": "管理员：在群里授权该群使用缩略图", "en": "Admin: allow thumbnails in this group"},
    "cmd.node": {"zh": "管理员：生成一条副节点安装命令", "en": "Admin: print a command that adds a worker"},
    "cmd.requeue": {"zh": "管理员：停止当前任务并重新排队", "en": "Admin: stop current jobs and queue them again"},
    "menu.help": {"zh": "使用说明", "en": "Help"},
    "menu.setting": {"zh": "我的设置", "en": "Settings"},
    "menu.status": {"zh": "运行状态", "en": "Status"},
    "menu.info": {"zh": "我的信息", "en": "My info"},
    "menu.checkin": {"zh": "每日签到", "en": "Check in"},
    "menu.ad": {"zh": "看广告", "en": "Watch ad"},
    "menu.merge": {"zh": "开始合并", "en": "Start merge"},
    "menu.merge_cancel": {"zh": "结束合并", "en": "Finish merge"},
    "menu.users": {"zh": "授权名单", "en": "Allow list"},
    "menu.announce": {"zh": "发布公告", "en": "Announce"},
    "menu.guest": {"zh": "游客开关", "en": "Guest switch"},
    "menu.bonus": {"zh": "加次数", "en": "Add credits"},
    "menu.sponsor": {"zh": "赞助换次数", "en": "Sponsor"},
    "pick.prompt": {
        "zh": "请选择语言。之后可以在设置里修改。\nChoose a language. You can change it later in Settings.",
        "en": "请选择语言。之后可以在设置里修改。\nChoose a language. You can change it later in Settings.",
    },
    "pick.saved": {"zh": "已设为中文。", "en": "Language set to English."},
    "lang.switched": {"zh": "语言已切换为中文。下方按钮已更新。", "en": "Language set to English. Bottom buttons updated."},
    "perm.denied": {
        "zh": "你还没有使用权限。\n你的 Telegram ID：{user_id}\n请将此 ID 提供给管理员添加。",
        "en": "You don't have access yet.\nYour Telegram ID: {user_id}\nSend this ID to an admin to be added.",
    },
    "perm.id_again": {"zh": "使用 /id 可再次查看 ID。", "en": "Use /id to see the ID again."},
    "perm.none": {"zh": "你没有使用权限。", "en": "You don't have access."},
    "unknown_id": {"zh": "未知", "en": "unknown"},
    "quota.exhausted": {
        "zh": "今天的免费保底已经用完，签到、系统赠送和赞助次数也没有了。\n发送 /checkin 每天可再获得 1 到 3 次签到次数。\n",
        "en": "Today's free allowance is used up, and you have no check-in, gift, or sponsorship credits.\n/checkin adds 1 to 3 check-in credits once a day.\n",
    },
    "quota.ad": {
        "zh": "看广告可获得 {reward} 次。点开广告后再点领取。\n",
        "en": "Watching an ad adds {reward} credits. Open the ad, then tap claim.\n",
    },
    "quota.contact": {
        "zh": "请通过社群群聊联系开发者升级权限。",
        "en": "Contact the developer in the community group to upgrade access.",
    },
    "guest.closed": {
        "zh": "非授权用户暂时不能使用。签到和生成都先停一下。",
        "en": "Guests are paused. Check-in and new sheets are off for now.",
    },
    "start.welcome": {
        "zh": "直接发送视频，或把视频作为文件发送，我会生成缩略图。\n不会预先完整下载大视频。\n\n下方按钮和 /help 里的命令是一样的。",
        "en": "Send a video, or send it as a file, and I'll make a thumbnail sheet.\nLarge videos are not downloaded in full first.\n\nThe buttons below do the same thing as the commands in /help.",
    },
    "help.lead": {"zh": "使用说明：\n", "en": "How to use:\n"},
    "help.1": {"zh": "1. 直接发送视频，或将视频作为文件发送。\n", "en": "1. Send a video, or send it as a file.\n"},
    "help.2": {"zh": "2. 使用 /setting 选择帧数与横竖布局。\n", "en": "2. Use /setting to choose frame count and grid.\n"},
    "help.3": {"zh": "3. 使用 /info 查看身份、用户组和次数。\n", "en": "3. Use /info for your identity, group, and credits.\n"},
    "help.4": {
        "zh": "4. {small}MB 以内按需读取，必要时可读取完整范围。\n",
        "en": "4. Files up to {small}MB are read as needed, including the full range if required.\n",
    },
    "help.5": {
        "zh": "5. 大视频初始读取预算 {initial}，按需提升至 {hard}，且不超过 {cap}MB。\n",
        "en": "5. Large videos start at a {initial} read budget, rise to {hard} if needed, and never pass {cap}MB.\n",
    },
    "help.6": {"zh": "6. 已读取分块会临时缓存，任务结束后自动删除。\n", "en": "6. Fetched chunks are cached for the job, then deleted.\n"},
    "help.7": {"zh": "7. 多人同时发送会按到达顺序排队，轮到你时自动开始。\n", "en": "7. Simultaneous jobs wait in arrival order and start on their own.\n"},
    "help.8": {"zh": "8. 以文件发送的视频，缩略图完成后可合并成一条文件消息。\n", "en": "8. A file-sent video can be packed with its sheet into one file message.\n"},
    "help.9": {"zh": "9. 已授权的群里，回复视频并 @ 机器人即可生成，次数扣发这条消息的人。授权用户也可以用 /thumb。任务和私聊共用队列。", "en": "9. In an allowed group, reply to a video and mention the bot. The person who sent that message spends a credit. Granted users can also use /thumb. It shares the private queue."},
    "mention.need_video": {"zh": "请回复一条视频，并 @ 我，即可生成。", "en": "Reply to a video and mention me to make a sheet."},
    "mention.unauthorized": {"zh": "这个群还没有授权。请管理员在群里发送 /group。", "en": "This group is not allowed yet. An admin should send /group here."},
    "help.10": {
        "zh": "\n10. 点「看广告」后，先点广告，再点领取。到账后我会告诉你。",
        "en": "\n10. Tap Watch ad, open the ad, then tap claim. I'll tell you when the credits arrive.",
    },
    "help.buttons": {"zh": "\n\n也可以直接点下方按钮。", "en": "\n\nYou can also use the buttons below."},
    "help.admin": {
        "zh": "\n\n管理员命令：\n/add 用户ID\n/del 用户ID\n/users\n/guest on|off\n/bonus 次数\n/announce 公告内容\n/group 在群里授权该群\n/thumb 回复视频生成缩略图",
        "en": "\n\nAdmin commands:\n/add user-id\n/del user-id\n/users\n/guest on|off\n/bonus amount\n/announce text\n/group allows this group\n/thumb replies to a video",
    },
    "help.admin_buttons": {
        "zh": "\n授权名单、发布公告、游客开关、加次数也可以点下方按钮。/add、/del 需要带用户 ID。/bonus 后面跟次数，例如 /bonus 20。",
        "en": "\nAllow list, Announce, Guest switch, and Add credits are buttons too. /add and /del need a user ID. /bonus takes a number, for example /bonus 20.",
    },
    "help.guest": {
        "zh": "\n\n游客每天有 {limit} 次免费保底。/checkin 每天可再获得 1 到 3 次签到次数。系统赠送由管理员增加。使用以前的结果不计入次数。",
        "en": "\n\nGuests get {limit} free generations a day. /checkin adds 1 to 3 check-in credits once a day. Admins can add system-gift credits. Reusing an old sheet is free.",
    },
    "help.guest_ad": {
        "zh": " 看广告可获得 {reward} 次系统赠送。",
        "en": " An ad adds {reward} system-gift credits.",
    },
    "id.line": {"zh": "你的 Telegram ID：{user_id}", "en": "Your Telegram ID: {user_id}"},
    "checkin.unavailable": {"zh": "签到暂时不可用。", "en": "Check-in is unavailable right now."},
    "checkin.already": {"zh": "今天已经签到过了。签到次数：{stored}", "en": "Already checked in today. Check-in credits: {stored}"},
    "checkin.ok": {
        "zh": "签到成功，获得 {gained} 次。签到次数：{total}\n这些次数可以留着，不占每天的免费保底。",
        "en": "Checked in, +{gained}. Check-in credits: {total}\nThese don't count against the daily free allowance.",
    },
    "ad.disabled": {"zh": "广告功能未开启。", "en": "Ads are turned off."},
    "ad.not_live": {"zh": "看广告还未接入。", "en": "Ads are not connected yet."},
    "ad.not_connected": {"zh": "看广告还没接上，稍后再试。", "en": "Ads are not connected yet. Try again later."},
    "ad.none": {"zh": "暂时没有广告，请稍后再试。", "en": "No ad right now. Try again later."},
    "ad.watch": {
        "zh": "先点广告，再点领取。到账 {reward} 次后我会告诉你。",
        "en": "Open the ad, then tap claim. I'll tell you when {reward} credits arrive.",
    },
    "ad.credited": {"zh": "看广告到账，获得 {reward} 次。系统赠送：{total}", "en": "Ad reward arrived, +{reward}. System gift: {total}"},
    "status.body": {
        "zh": "运行状态：正常\n缩略图：{preset} / {width}px\n发送方式：{delivery}\n分块缓存：{cache}MB 内存 + 临时磁盘去重\n小文件阈值：{small}MB\n大视频预算：初始 {initial}，按需至 {hard}，最高 {cap}MB\n任务队列：处理中 {running}，排队 {waiting}（并发 {concurrency}）",
        "en": "Status: ok\nSheet: {preset} / {width}px\nDelivery: {delivery}\nChunk cache: {cache}MB memory + temp disk dedupe\nSmall-file threshold: {small}MB\nLarge-video budget: {initial} at first, up to {hard}, cap {cap}MB\nQueue: running {running}, waiting {waiting} (concurrency {concurrency})",
    },
    "setting.title": {"zh": "缩略图设置", "en": "Thumbnail settings"},
    "setting.layout": {"zh": "缩略图布局：{preset}", "en": "Sheet layout: {preset}"},
    "setting.delivery": {"zh": "发送格式：{delivery} · {pack}", "en": "Send format: {delivery} · {pack}"},
    "setting.theme": {"zh": "主题设置：{theme}", "en": "Theme settings: {theme}"},
    "setting.lang": {"zh": "语言：{language}", "en": "Language: {language}"},
    "setting.watermark": {"zh": "水印：{state}", "en": "Watermark: {state}"},
    "wm.on": {"zh": "开", "en": "on"},
    "wm.off": {"zh": "关", "en": "off"},
    "wm.button_on": {"zh": "✅ 水印：开", "en": "✅ Watermark: on"},
    "wm.button_off": {"zh": "🚫 水印：关", "en": "🚫 Watermark: off"},
    "wm.denied": {"zh": "只有授权用户可以关闭水印。", "en": "Only authorized users can turn the watermark off."},
    "wm.saved_on": {"zh": "水印已打开。", "en": "Watermark on."},
    "wm.saved_off": {"zh": "水印已关闭。", "en": "Watermark off."},
    "wm.edit": {"zh": "✏️ 水印文案", "en": "✏️ Watermark text"},
    "wm.ask_zh": {"zh": "请发送中文水印，不超过 32 个字。点其他按钮取消。", "en": "Send the Chinese watermark, up to 32 characters. Tap another button to cancel."},
    "wm.ask_en": {"zh": "请发送英文水印，不超过 32 个字。", "en": "Send the English watermark, up to 32 characters."},
    "wm.bad": {"zh": "水印不能为空，且不超过 32 个字。", "en": "The watermark must be 1–32 characters."},
    "wm.done": {"zh": "水印已保存。\n中文：{zh}\n英文：{en}", "en": "Watermark saved.\nChinese: {zh}\nEnglish: {en}"},
    "wm.admin": {"zh": "水印文案：{zh} / {en}", "en": "Watermark text: {zh} / {en}"},
    "setting.hint": {
        "zh": "点一个分类展开，再选具体项。\n展开和收起都改这一条消息，不会另发一条。\n点返回回到分类。",
        "en": "Tap a category, then pick an option.\nOpening and closing edit this message. Nothing new is sent.\nBack returns to the categories.",
    },
    "setnav.layout": {"zh": "🎞 缩略图布局", "en": "🎞 Sheet layout"},
    "setnav.delivery": {"zh": "📤 发送格式", "en": "📤 Send format"},
    "setnav.theme": {"zh": "🎨 主题设置", "en": "🎨 Theme settings"},
    "setnav.lang": {"zh": "🌐 界面语言", "en": "🌐 Language"},
    "setnav.wm": {"zh": "💧 水印设置", "en": "💧 Watermark settings"},
    "setnav.admin": {"zh": "⚙️ 管理员设置", "en": "⚙️ Admin"},
    "setnav.back": {"zh": "◀️ 返回", "en": "◀️ Back"},
    "delivery.file": {"zh": "文件发送（原图）", "en": "File (original)"},
    "delivery.media": {"zh": "媒体发送（TG压缩）", "en": "Media (TG compress)"},
    "packmode.merged": {"zh": "合并发送成品", "en": "Send together"},
    "packmode.separate": {"zh": "单独发送成品", "en": "Send separately"},
    "theme.potplayer": {"zh": "PotPlayer 风格", "en": "PotPlayer"},
    "theme.black_bg": {"zh": "黑底白字", "en": "Black background"},
    "theme.white_bg": {"zh": "白底黑字", "en": "White background"},
    "theme.pure_image": {"zh": "纯图无信息", "en": "Image only"},
    "theme.minimal_black": {"zh": "极简模式：黑", "en": "Minimal black"},
    "theme.minimal_white": {"zh": "极简模式：白", "en": "Minimal white"},
    "preset.frames": {"zh": "{count}帧 {cols}x{rows}", "en": "{count} frames {cols}x{rows}"},
    "fwdgate.on": {"zh": "📨 转发管理员：开", "en": "📨 Forward to admin: on"},
    "fwdgate.off": {"zh": "📨 转发管理员：关", "en": "📨 Forward to admin: off"},
    "fwdgate.opened": {"zh": "已打开", "en": "Turned on"},
    "fwdgate.closed": {"zh": "已关闭", "en": "Turned off"},
    "setting.saved": {"zh": "设置已保存。", "en": "Saved."},
    "setting.same": {"zh": "当前已是这个设置。", "en": "Already set."},
    "setting.bad": {"zh": "设置参数无效。", "en": "That setting is invalid."},
    "setting.bad_theme": {"zh": "主题无效。", "en": "That theme is invalid."},
    "setting.bad_delivery": {"zh": "发送方式无效。", "en": "That delivery mode is invalid."},
    "setting.no_right": {"zh": "没有权限。", "en": "Not allowed."},
    "admin.only": {"zh": "此命令仅限管理员使用。", "en": "Admins only."},
    "node.private": {"zh": "请在私聊里获取安装命令。", "en": "Ask for the install command in a private chat."},
    "node.unavailable": {"zh": "主服务器还没准备好安装命令。", "en": "The main server is not ready to mint a node command."},
    "node.hint": {
        "zh": "Termux 不用 root，打开后直接整段粘贴。Linux 服务器要先 sudo -i，看到 # 再粘贴。不要输入主服务器密码。手机休眠或划掉 Termux，这个节点会掉线。",
        "en": "On Termux, paste as-is; root is not required. On a Linux server, run sudo -i first. Do not type the main server password. The phone node stops if Termux is closed or the phone sleeps.",
    },
    "requeue.done": {
        "zh": "已停止 {count} 个任务，并重新排队。不会重复扣次数。",
        "en": "Stopped {count} jobs and queued them again. No extra credit was used.",
    },
    "requeue.notice": {"zh": "已停止，正在重新排队。", "en": "Stopped. Queued again."},
    "requeue.empty": {"zh": "现在没有正在处理或排队的任务。", "en": "Nothing is running or waiting."},
    "users.admins": {"zh": "管理员：{ids}", "en": "Admins: {ids}"},
    "users.allowed": {"zh": "授权用户：{ids}", "en": "Allowed users: {ids}"},
    "users.none": {"zh": "暂无", "en": "none"},
    "users.bad_format": {"zh": "格式错误，请使用 /{command} 用户ID", "en": "Bad format. Use /{command} user-id"},
    "users.added": {"zh": "已添加用户：{user_id}", "en": "Added user: {user_id}"},
    "users.already": {"zh": "用户已在授权名单中：{user_id}", "en": "Already allowed: {user_id}"},
    "users.admin_stuck": {"zh": "管理员由环境变量配置，不能通过 /del 删除。", "en": "Admins come from the environment and cannot be removed with /del."},
    "users.removed": {"zh": "已删除用户：{user_id}", "en": "Removed user: {user_id}"},
    "users.missing": {"zh": "用户不在授权名单中：{user_id}", "en": "Not on the allow list: {user_id}"},
    "guest.open": {"zh": "开放", "en": "open"},
    "guest.shut": {"zh": "已关闭", "en": "closed"},
    "guest.switch": {
        "zh": "非授权用户使用：{state}\n已记录的非授权用户：{known} 人\n授权用户和管理员不受影响。",
        "en": "Guest access: {state}\nKnown guests: {known}\nAllowed users and admins are unchanged.",
    },
    "bonus.pick": {
        "zh": "选一种加次数方式。\n只加系统赠送，不加每天的免费保底和签到次数。\n点其他按钮可取消。",
        "en": "Choose how to add credits.\nThis adds system-gift credits only, not the daily allowance or check-in.\nTap another button to cancel.",
    },
    "bonus.mode_fixed": {"zh": "全部人固定次数", "en": "Fixed amount for everyone"},
    "bonus.mode_random": {"zh": "🎁 盲盒", "en": "🎁 Mystery box"},
    "bonus.mode_one": {"zh": "指定人加次数", "en": "Add credits to one person"},
    "bonus.ask": {
        "zh": "请发送要增加的次数，1 到 {max}。\n加给已经出现过的所有人，包括授权用户和管理员。",
        "en": "Send a number from 1 to {max}.\nIt goes to everyone who has already appeared, including allowed users and admins.",
    },
    "bonus.ask_random": {
        "zh": "请发送随机范围，例如 1 5。\n两个数都要在 1 到 {max}，小的在前。\n发完再选 24、48 或 72 小时。次数要等用户自己打开才加上。",
        "en": "Send a range, for example 1 5.\nBoth numbers from 1 to {max}, smaller first.\nThen pick 24, 48, or 72 hours. Credits are added only when someone opens it.",
    },
    "bonus.ask_one": {
        "zh": "请发送用户 ID 和次数，例如 123456789 20。\n次数范围 1 到 {max}。\n授权用户和管理员也会加上。",
        "en": "Send a user ID and an amount, for example 123456789 20.\nAmount is 1 to {max}.\nAllowed users and admins are included.",
    },
    "bonus.bad_random": {
        "zh": "格式不对。请发送两个整数，小的在前，例如 1 5。",
        "en": "Bad format. Send two integers, smaller first, for example 1 5.",
    },
    "bonus.bad_one": {
        "zh": "格式不对。请发送用户 ID 和次数，例如 123456789 20。",
        "en": "Bad format. Send a user ID and an amount, for example 123456789 20.",
    },
    "bonus.done_random": {
        "zh": "已给 {count} 人随机增加系统赠送。\n每人 {low} 到 {high} 次，一共 {total} 次。\n授权用户也会加上。之后新来的不会自动带上这次的次数。",
        "en": "Added a random system-gift amount to {count} people.\nEach got {low} to {high}, {total} in total.\nAllowed users are included. Later newcomers don't inherit this.",
    },
    "bonus.random_notice": {
        "zh": "🎲 次数盲盒开了\n\n没有人提前知道数字。\n你拆到的是 {amount} 次。\n\n这 {amount} 次已经加入系统赠送次数。",
        "en": "🎲 Credit mystery box\n\nNobody knew the number ahead of time.\nYou opened {amount}.\n\nThese {amount} credits are now in your system gifts.",
    },
    "bonus.pick_life": {
        "zh": "范围是 {low} 到 {high} 次。\n再选有效期。发出去之后，用户在时间内点按钮才会得到随机次数。",
        "en": "The range is {low} to {high}.\nPick how long it stays open. Credits are added only when someone taps the button in time.",
    },
    "bonus.life_24": {"zh": "24 小时", "en": "24 hours"},
    "bonus.life_48": {"zh": "48 小时", "en": "48 hours"},
    "bonus.life_72": {"zh": "72 小时", "en": "72 hours"},
    "bonus.life_bad": {
        "zh": "请先发送范围，再选有效期。",
        "en": "Send the range first, then pick how long it lasts.",
    },
    "bonus.box_sent": {
        "zh": "盲盒已发出。\n每人 {low} 到 {high} 次，有效期 {hours} 小时，到 {until}。",
        "en": "Mystery box sent.\nEach open is {low} to {high}, valid {hours} hours, until {until}.",
    },
    "bonus.box_mail": {
        "zh": "通知已发给 {sent} 人，失败 {failed} 人。\n还有 {silent} 人没和机器人私聊过，所以没有按钮，也不会得到次数。",
        "en": "Notices sent to {sent}, failed {failed}.\n{silent} more have no private chat, so they got no button and no credits.",
    },
    "bonus.box_mail_partial": {
        "zh": "通知发出 {sent} 人，失败 {failed} 人，还有 {unsent} 人没发。\nTelegram 还在限制发送，大约 {wait}。\n没收到按钮的人打不开，也不会得到次数。",
        "en": "Notices sent {sent}, failed {failed}, not attempted {unsent}.\nTelegram is still limiting sends for about {wait}.\nPeople who never got the button cannot open it and get nothing.",
    },
    "bonus.box_notice": {
        "zh": "您收到一个次数盲盒🎁\n\n点下面的按钮打开。\n打开后会随机得到系统赠送次数。\n\n⏰ 有效期 {hours} 小时\n截止 {until}（北京时间）",
        "en": "You received a credit mystery box 🎁\n\nTap the button below to open it.\nYou will get a random system-gift amount.\n\n⏰ Valid for {hours} hours\nUntil {until} (Beijing time)",
    },
    "bonus.box_open": {"zh": "🎁 打开盲盒", "en": "🎁 Open"},
    "bonus.box_opened": {
        "zh": "🎉 盲盒已打开\n\n你得到 {amount} 次。\n已经加进系统赠送。",
        "en": "🎉 Box opened\n\nYou got {amount} credits.\nThey're in your system gifts now.",
    },
    "bonus.box_expired": {
        "zh": "⌛ 盲盒已过期\n\n这次过了有效期。\n打不开了。",
        "en": "⌛ This box has expired\n\nThe time ran out.\nIt can't be opened.",
    },
    "bonus.box_report": {
        "zh": "🎁 盲盒已结束\n\n范围 {low} 到 {high} 次\n截止 {until}\n\n有 {people} 人打开。\n一共领取了 {total} 次。",
        "en": "🎁 Mystery box ended\n\nRange {low} to {high}\nUntil {until}\n\n{people} people opened it.\nThey claimed {total} credits.",
    },
    "bonus.box_again": {"zh": "你已经开过这个盲盒了。", "en": "You already opened this box."},
    "bonus.box_expired_again": {"zh": "这个盲盒已经过期了。", "en": "This box has already expired."},
    "bonus.box_missing": {"zh": "这个盲盒不存在。", "en": "This box is gone."},
    "bonus.box_flood": {
        "zh": "Telegram 还在限制发送，大约 {wait}。这次没有发出去。",
        "en": "Telegram is still limiting sends for about {wait}. Nothing was sent.",
    },
    "bonus.notice_done": {
        "zh": "已私聊通知 {sent} 人，失败 {failed} 人。\n还有 {silent} 人没和机器人私聊过，次数已加上，但通知发不出去。",
        "en": "Privately notified {sent}, failed {failed}.\n{silent} more got the credits but have no private chat, so no notice went out.",
    },
    "bonus.notice_partial": {
        "zh": "次数已经加上。\n私聊通知发出 {sent} 人，失败 {failed} 人，还有 {unsent} 人没发。\nTelegram 还在限制发送，大约 {wait}。",
        "en": "Credits are already added.\nNotices sent {sent}, failed {failed}, not attempted {unsent}.\nTelegram is still limiting sends for about {wait}.",
    },
    "bonus.done_one": {
        "zh": "已给 {user_id} 增加 {amount} 次系统赠送。",
        "en": "Added {amount} system-gift credits to {user_id}.",
    },
    "bonus.skip_grant": {
        "zh": "这个人已经是授权用户或管理员，次数不限，没有加。",
        "en": "That person is already allowed or an admin, so nothing was added.",
    },
    "bonus.bad": {
        "zh": "格式错误，请使用 /bonus 次数，例如 /bonus 20。范围 1 到 {max}。",
        "en": "Bad format. Use /bonus amount, for example /bonus 20. Range 1 to {max}.",
    },
    "bonus.plain_bad": {
        "zh": "请发送 1 到 {max} 的整数，或点其他按钮取消。",
        "en": "Send an integer from 1 to {max}, or tap another button to cancel.",
    },
    "bonus.done": {
        "zh": "已给 {count} 人各增加 {amount} 次系统赠送。\n先扣每天的免费保底，再用签到次数，然后系统赠送，最后才用赞助次数。\n授权用户和管理员也会加上。之后新来的不会自动带上这次的次数。",
        "en": "Added {amount} system-gift credits to each of {count} people.\nFree allowance is spent first, then check-in, then gifts, and sponsorship last.\nAllowed users and admins are included. Later newcomers don't inherit this.",
    },
    "unknown_command": {"zh": "未知命令，请使用 /help 查看可用命令。", "en": "Unknown command. Use /help."},
    "group.admin_only": {"zh": "此命令仅限管理员使用。", "en": "Admins only."},
    "group.where": {"zh": "请在要授权的群里发送 /group。", "en": "Send /group inside the group you want to allow."},
    "group.not_ready": {"zh": "群授权还没准备好。", "en": "Group access isn't ready."},
    "group.revoked": {"zh": "已取消这个群的缩略图授权。", "en": "Thumbnail access removed for this group."},
    "group.was_off": {"zh": "这个群本来就没有授权。", "en": "This group was not allowed."},
    "group.allowed": {"zh": "已授权这个群。授权用户或管理员回复视频并发送 /thumb 即可生成。", "en": "This group is allowed. An allowed user or admin replies to a video with /thumb."},
    "group.already": {"zh": "这个群已经授权过了。", "en": "This group is already allowed."},
    "thumb.where": {"zh": "请在已授权的群里回复视频，再发送 /thumb。", "en": "Reply to a video in an allowed group, then send /thumb."},
    "thumb.not_allowed": {"zh": "这个群还没有授权。请管理员在群里发送 /group。", "en": "This group isn't allowed. An admin should send /group here."},
    "thumb.who": {"zh": "只有授权用户或管理员可以在群里生成缩略图。", "en": "Only an allowed user or an admin can make sheets in a group."},
    "thumb.reply": {"zh": "请回复一条视频，再发送 /thumb。", "en": "Reply to a video, then send /thumb."},
    "thumb.queue": {"zh": "任务队列还没准备好。", "en": "The job queue isn't ready."},
    "need.video": {"zh": "请发送视频文件，或把视频作为 document 发送给我。", "en": "Send a video file, or send the video as a document."},
    "merge.none": {"zh": "ℹ️ 没有等待中的合并任务。", "en": "ℹ️ No merge is waiting."},
    "merge.none_now": {"zh": "ℹ️ 当前没有等待中的合并任务。", "en": "ℹ️ No merge is waiting."},
    "merge.cancelled": {"zh": "✓ 已取消当前合并任务。", "en": "✓ Merge cancelled."},
    "merge.status": {
        "zh": "⏱ {got}/{expected} 已收, 还差 {remain} 条。\n5 秒静默后开始合并。\n取消: /merge cancel",
        "en": "⏱ {got}/{expected} received, {remain} to go.\nMerges after 5 seconds of quiet.\nCancel: /merge cancel",
    },
    "merge.busy": {
        "zh": "已经在接收了。发完后点「结束合并」，或再等两分钟会自动合并。",
        "en": "Already receiving. Tap Finish merge, or wait two minutes.",
    },
    "merge.armed": {
        "zh": "开始接收。把要合并的图片和视频发过来。\n点「结束合并」，或两分钟没有新内容会自动合并。\n不想要了发送 /merge cancel。",
        "en": "Receiving. Send the photos and videos to merge.\nTap Finish merge, or it merges after two minutes with nothing new.\nSend /merge cancel to drop them.",
    },
    "merge.progress": {
        "zh": "已收 {n} 条。点「结束合并」，或两分钟没有新内容会自动合并。",
        "en": "{n} received. Tap Finish merge, or it merges after two minutes with nothing new.",
    },
    "merge.idle_empty": {
        "zh": "没有收到媒体，合并已结束。",
        "en": "No media arrived, so the merge ended.",
    },
    "merge.wait_next": {"zh": "⏱ {got}/{expected}, 等待第 {next} 条...", "en": "⏱ {got}/{expected}, waiting for item {next}..."},
    "merge.soon": {"zh": "⏱ {got}/{expected}, 5 秒后开始合并...", "en": "⏱ {got}/{expected}, merging in 5 seconds..."},
    "merge.empty": {"zh": "✗ 没有可合并的媒体 (全部 file_id 缺失)。请重新 /merge。", "en": "✗ Nothing to merge (file ids missing). Send /merge again."},
    "merge.batch_fail": {"zh": "⚠️ 第 {start}-{end} 条合并失败: {error}", "en": "⚠️ Items {start}-{end} failed: {error}"},
    "merge.summary": {"zh": "✓ 已合并 {expected} 条 ({photos} 图 + {videos} 视频)", "en": "✓ Merged {expected} ({photos} photos + {videos} videos)"},
    "merge.sent": {"zh": "  成功发送 {sent}/{total} 条", "en": "  Sent {sent}/{total}"},
    "merge.stale": {
        "zh": "✗ 第 {indexes} 条 file_id 已失效 (Telegram 缓存已清理)。\n  请在 Telegram 长按原消息 → 引用回复 → 把那条转发给我。\n  然后重新发送 /merge 即可。",
        "en": "✗ Items {indexes} have expired file ids.\n  Long-press the original, reply to it, and forward it here.\n  Then send /merge again.",
    },
    "announce.hint": {
        "zh": "请发送公告内容。支持 Markdown：\n**粗体**、__斜体__、`代码`、[文字](链接)",
        "en": "Send the announcement. Markdown:\n**bold**, __italic__, `code`, [text](link)",
    },
    "announce.long": {"zh": "公告太长，请控制在 4000 字以内。", "en": "Too long. Keep it under 4000 characters."},
    "announce.preview": {"zh": "公告预览，确认后才会发给用户。\n\n", "en": "Preview. It is sent only after you confirm.\n\n"},
    "announce.confirm": {"zh": "确认发布", "en": "Publish"},
    "announce.edit": {"zh": "重新编辑", "en": "Edit again"},
    "announce.bad_md": {"zh": "Markdown 无法预览，请修改后再发。\n{error}", "en": "That Markdown can't be previewed. Edit it and send again.\n{error}"},
    "announce.not_yours": {"zh": "这不是你的公告。", "en": "That isn't your announcement."},
    "announce.send_new": {"zh": "请发送新内容", "en": "Send the new text"},
    "announce.publishing": {"zh": "开始发布", "en": "Publishing"},
    "announce.progress": {"zh": "正在发布公告… 共 {count} 人", "en": "Publishing… {count} people"},
    "announce.partial": {
        "zh": "公告只发出一部分。成功 {sent} 人，失败 {failed} 人，还有 {unsent} 人没发。\n账号还在被 Telegram 限制，预计还要等 {wait}，之后再发一次即可。",
        "en": "Only part of the announcement went out. Sent {sent}, failed {failed}, not attempted {unsent}.\nTelegram is still limiting this account for about {wait}. Send it again after that.",
    },
    "announce.blocked": {
        "zh": "公告没有发出。账号还在被 Telegram 限制，预计还要等 {wait}。",
        "en": "Nothing was sent. Telegram is still limiting this account for about {wait}.",
    },
    "announce.done": {"zh": "公告已发布。成功 {sent} 人，失败 {failed} 人。", "en": "Published. Sent {sent}, failed {failed}."},
    "info.title": {"zh": "账号信息", "en": "Account"},
    "info.name": {"zh": "名字：{name}", "en": "Name: {name}"},
    "info.unset": {"zh": "未设置", "en": "not set"},
    "info.username": {"zh": "用户名：{name}", "en": "Username: {name}"},
    "info.no_username": {"zh": "用户名：无", "en": "Username: none"},
    "info.id": {"zh": "Telegram ID：{user_id}", "en": "Telegram ID: {user_id}"},
    "info.groups": {"zh": "用户组", "en": "Groups"},
    "info.role_guest": {"zh": "❌ 游客：有次数限制", "en": "❌ Guest: limited credits"},
    "info.role_guest_current": {"zh": "✅ 游客：有次数限制", "en": "✅ Guest: limited credits"},
    "info.role_grant": {"zh": "❌ 授权用户：次数不限", "en": "❌ Allowed: unlimited"},
    "info.role_grant_current": {"zh": "✅ 授权用户：次数不限", "en": "✅ Allowed: unlimited"},
    "info.role_admin": {"zh": "❌ 管理员：次数不限", "en": "❌ Admin: unlimited"},
    "info.role_admin_current": {"zh": "✅ 管理员：次数不限", "en": "✅ Admin: unlimited"},
    "info.credits": {"zh": "次数", "en": "Credits"},
    "info.daily": {"zh": "每日免费保底：{remaining}/{limit}", "en": "Daily free allowance: {remaining}/{limit}"},
    "info.checkin": {"zh": "每日签到：{balance}（{status}）", "en": "Check-in credits: {balance} ({status})"},
    "info.checked": {"zh": "今天已签到", "en": "checked in today"},
    "info.not_checked": {"zh": "今天还没签到", "en": "not checked in today"},
    "info.gift": {"zh": "系统赠送：{balance}", "en": "System gift: {balance}"},
    "info.sponsor": {"zh": "赞助次数：{balance}", "en": "Sponsorship credits: {balance}"},
    "info.spend_order": {
        "zh": "先用每日免费保底，再用签到次数，再用系统赠送，最后用赞助次数。",
        "en": "Free allowance first, then check-in, then gifts, then sponsorship.",
    },
    "info.unlimited": {"zh": "使用次数：不限", "en": "Uses: unlimited"},
    "info.unlimited_note": {
        "zh": "免费保底、签到、赞助和系统赠送只统计游客。",
        "en": "Credit buckets apply to guests only.",
    },
    "info.grant_until": {"zh": "授权到期：{date}", "en": "Access until: {date}"},
    "info.reuse_note": {
        "zh": "使用以前的生成结果不计入次数。",
        "en": "Reusing an old sheet does not use a credit.",
    },
    "stargate.on": {"zh": "⭐ 赞助支付：开", "en": "⭐ Sponsorship: on"},
    "stargate.off": {"zh": "⭐ 赞助支付：关", "en": "⭐ Sponsorship: off"},
    "stargate.opened": {"zh": "已打开赞助支付。游客可以买次数。", "en": "Sponsorship payments are on. Guests can buy credits."},
    "stargate.closed": {"zh": "已关闭赞助支付。已经买到的次数还在。", "en": "Sponsorship payments are off. Credits already bought stay."},
    "sponsor.off": {"zh": "赞助支付没开。", "en": "Sponsorship payments are off."},
    "sponsor.unlimited": {"zh": "你的次数不限，不用买。", "en": "Your uses are unlimited. No need to buy credits."},
    "sponsor.private": {"zh": "请到私聊里购买。", "en": "Open a private chat to buy credits."},
    "sponsor.pick": {
        "zh": "✨ 选一档赞助\n\n📦 次数档\n加在你自己身上\n不过期，不能转给别人\n\n⭐ 授权档\n180 天内无限使用\n可以关闭水印\n\n如无法购买星星\n请联系管理员 @killsirbot",
        "en": "✨ Pick a pack\n\n📦 Credits\nStay on your account\nThey do not expire\nThey cannot be transferred\n\n⭐ Access\nUnlimited use for 180 days\nYou can turn the watermark off\n\nIf you can't buy Stars\nContact the admin @killsirbot",
    },
    "sponsor.explain_credits": {
        "zh": "📦 {stars} 星 · {credits} 次\n\n这一档买的是赞助次数。\n\n· 加在你自己身上\n· 不过期\n· 不能转给别人\n\n使用顺序\n先扣每日免费\n再扣签到\n再扣系统赠送\n最后才扣赞助次数\n\n签到不受影响\n用完了还可以继续签到，把次数囤起来。",
        "en": "📦 {stars} Stars · {credits} credits\n\nThis pack buys sponsorship credits.\n\n· They stay on your account\n· They do not expire\n· They cannot be transferred\n\nSpend order\nFree allowance first\nThen check-in\nThen gifts\nSponsorship credits last\n\nCheck-in still works\nYou can keep saving credits after these run out.",
    },
    "sponsor.explain_grant": {
        "zh": "⭐ {stars} 星 · 授权 {days} 天\n\n这一档是升级为授权用户。\n\n· 有效期内无限使用\n· 可以关闭水印\n· 仍然可以签到，把次数囤起来\n\n到期之后\n回到游客。",
        "en": "⭐ {stars} Stars · {days} days of access\n\nThis pack makes you an authorized user.\n\n· Unlimited use while it lasts\n· You can turn the watermark off\n· You can still check in and save credits\n\nAfter it ends\nYou return to guest.",
    },
    "sponsor.invoice_credits": {"zh": "{stars} 星，{credits} 次赞助次数", "en": "{stars} Stars, {credits} sponsorship credits"},
    "sponsor.invoice_grant": {"zh": "{stars} 星，授权 {days} 天", "en": "{stars} Stars, {days} days of access"},
    "sponsor.pack": {"zh": "{stars} 星 · {credits} 次", "en": "{stars} Stars · {credits} credits"},
    "sponsor.grant_pack": {"zh": "{stars} 星 · 授权 {days} 天", "en": "{stars} Stars · {days} days access"},
    "sponsor.paid": {"zh": "已到账 {credits} 次。赞助次数：{balance}", "en": "Added {credits} credits. Sponsorship balance: {balance}"},
    "sponsor.grant_paid": {"zh": "已升级为授权用户，到 {date}。这期间次数不限。", "en": "You are an authorized user until {date}. Uses are unlimited until then."},
    "sponsor.refund": {"zh": "退还这次未使用的", "en": "Refund unused"},
    "sponsor.refunded": {"zh": "已退回 {stars} 星，并扣回这次的 {credits} 次。", "en": "Refunded {stars} Stars and removed those {credits} credits."},
    "sponsor.used": {"zh": "这次购买已经用过，不能退。星星只能整笔退。", "en": "This pack was already used, so it cannot be refunded. Stars refunds are all or nothing."},
    "sponsor.refund_fail": {"zh": "退款没有完成，次数还在。", "en": "Refund did not finish. Your credits are unchanged."},
    "sponsor.closed_guest": {"zh": "游客功能关着，现在不能买。", "en": "Guest access is paused, so packs are off."},
    "info.closed": {"zh": "使用状态：已关闭", "en": "Access: paused"},
    "forward.title": {"zh": "✅ 任务完成", "en": "✅ Job finished"},
    "forward.user": {
        "zh": "👤 {label}\n🆔 <a href=\"tg://user?id={user_id}\">{user_id}</a>",
        "en": "👤 {label}\n🆔 <a href=\"tg://user?id={user_id}\">{user_id}</a>",
    },
    "forward.user_plain": {"zh": "👤 {label}", "en": "👤 {label}"},
    "forward.count": {"zh": "📦 本次 {count} 个", "en": "📦 This batch: {count}"},
    "forward.quota": {"zh": "💳 当前额度", "en": "💳 Credits now"},
    "forward.quota_unknown": {"zh": "额度暂不可用", "en": "Credits unavailable"},
    "forward.done": {"zh": "用户 {label} (<a href=\"tg://user?id={user_id}\">{user_id}</a>) 完成 {count} 个任务", "en": "User {label} (<a href=\"tg://user?id={user_id}\">{user_id}</a>) finished {count} jobs"},
    "forward.done_plain": {"zh": "用户 {label} 完成 {count} 个任务", "en": "User {label} finished {count} jobs"},
    "pack.file": {
        "zh": "这个视频是按文件发送的，Telegram 不能直接内嵌播放。\n要不要把缩略图和原文件合并成一条？合并后仍是文件形式。",
        "en": "This video was sent as a file, so Telegram can't play it inline.\nPack the sheet and the original into one message? It stays a file.",
    },
    "pack.inline": {
        "zh": "要不要把缩略图和原视频合并成一条消息，方便转发？",
        "en": "Pack the sheet and the video into one message so it's easier to forward?",
    },
    "pack.yes": {"zh": "合并为一条", "en": "Pack into one"},
    "pack.no": {"zh": "不用了", "en": "No thanks"},
    "pack.expired_toast": {"zh": "按钮已失效。", "en": "That button expired."},
    "pack.offer_expired_toast": {"zh": "这条询问已过期。", "en": "That prompt expired."},
    "pack.offer_expired": {"zh": "这条合并询问已过期。", "en": "That pack prompt expired."},
    "pack.not_yours": {"zh": "这不是你的任务。", "en": "That isn't your job."},
    "pack.ok": {"zh": "好的", "en": "OK"},
    "pack.kept": {"zh": "好的，保持分开发送。", "en": "OK, leaving them separate."},
    "pack.as_file_toast": {"zh": "将以文件形式发送，请稍候", "en": "Sending as a file, please wait"},
    "pack.as_file": {
        "zh": "图片无法和文件视频合成相册，将以文件形式发送（仍是一条消息）。\n大文件可能较慢，请稍候…",
        "en": "A photo can't share an album with a file-video, so this goes out as files (still one message).\nLarge files can be slow…",
    },
    "pack.merging_toast": {"zh": "正在合并，请稍候", "en": "Packing, please wait"},
    "pack.merging": {"zh": "正在把缩略图和视频合成一条消息…", "en": "Packing the sheet and video into one message…"},
    "pack.fail": {"zh": "合并发送失败，请稍后重试。", "en": "Packing failed. Try again later."},
    "pack.done_file": {"zh": "已合并为一条文件消息，可长按转发。", "en": "Packed into one file message. Long-press to forward."},
    "pack.done_media": {"zh": "已合并为一条消息，可长按转发。", "en": "Packed into one message. Long-press to forward."},
    "reuse.prompt": {
        "zh": "这个视频已经有生成记录，别人生成过的也可以用。\n要直接使用之前的缩略图，还是重新生成？",
        "en": "This video already has a sheet, including one made by someone else.\nUse the previous sheet, or make a new one?",
    },
    "reuse.yes": {"zh": "使用之前的", "en": "Use previous"},
    "reuse.no": {"zh": "重新生成", "en": "Regenerate"},
    "reuse.sent_group": {"zh": "已把之前的缩略图发给你，并引用了原视频。这次不计入生成次数。", "en": "Sent the previous sheet, quoting the video. This doesn't use a credit."},
    "reuse.sent_private": {"zh": "已把之前的图片和视频合并成一条发给你。这次不计入生成次数。", "en": "Sent the previous sheet and video as one message. This doesn't use a credit."},
    "reuse.sent_toast": {"zh": "已发送", "en": "Sent"},
    "reuse.fail_toast": {"zh": "发送失败", "en": "Send failed"},
    "reuse.stale": {"zh": "之前的记录已失效，无法发送。可以再发一次并选择重新生成。", "en": "That saved sheet is gone. Send the video again and choose regenerate."},
    "reuse.quota": {"zh": "今天的次数已用完，可先签到", "en": "No generations left today. Check in first"},
    "reuse.quota_ad": {"zh": "或看广告", "en": " or watch an ad"},
    "reuse.go": {"zh": "开始重新生成", "en": "Regenerating"},
    "reuse.note_free": {"zh": "好的，重新生成。", "en": "OK, regenerating."},
    "reuse.note_paid": {"zh": "好的，重新生成。这次会计入次数。", "en": "OK, regenerating. This uses a credit."},
    "reuse.guest_closed": {"zh": "非授权用户暂时不能使用", "en": "Guests are paused"},
    "progress.metadata": {"zh": "📂 正在读取视频信息", "en": "📂 Reading video info"},
    "progress.node": {"zh": "🖥 {name}", "en": "🖥 {name}"},
    "node.main": {"zh": "主节点", "en": "Main node"},
    "node.worker": {"zh": "副节点 {n}", "en": "Worker {n}"},
    "progress.frames": {"zh": "🎞 正在截取画面", "en": "🎞 Extracting frames"},
    "progress.compose": {"zh": "🧩 正在排版缩略图", "en": "🧩 Composing the sheet"},
    "progress.prepare_upload": {"zh": "✨ 正在准备上传", "en": "✨ Preparing the image"},
    "progress.working": {"zh": "⚙️ 正在处理", "en": "⚙️ Working"},
    "progress.upload": {"zh": "📤 正在上传成品", "en": "📤 Uploading the sheet"},
    "progress.pack": {"zh": "📎 正在发送图片和原视频", "en": "📎 Sending the sheet and video"},
    "progress.pack_media": {"zh": "🎬 正在合并成一条消息", "en": "🎬 Packing into one message"},
    "progress.remux_dl": {"zh": "⬇️ 正在读取原文件", "en": "⬇️ Reading the original file"},
    "progress.remux": {"zh": "🎚 正在封装成可播放视频", "en": "🎚 Remuxing to a playable video"},
    "queue.turn": {"zh": "轮到你了，开始处理。", "en": "Your turn. Starting."},
    "queue.joined": {
        "zh": "⏳ 已加入队列，按到达顺序处理。\n前面还有 {ahead} 个任务\n文件：{name}\n请稍候，轮到时会自动开始。",
        "en": "⏳ Queued in arrival order.\n{ahead} jobs ahead\nFile: {name}\nIt starts automatically when it's your turn.",
    },
    "queue.batch": {
        "zh": "已加入队列，按到达顺序处理。\n后面还有 {count} 个\n正在处理的会显示进度，轮到时自动开始。",
        "en": "Queued in arrival order.\n{count} more after this\nThe active job shows progress. The next one starts on its own.",
    },
    "flood.notice": {
        "zh": "Telegram 正在限制发送，预计 {when} 恢复。这段时间发视频不会开始生成，也不扣次数。到点后再发一次就行。",
        "en": "Telegram is limiting sends until about {when}. Videos sent before then won't start, and won't use a credit. Send again after that.",
    },
    "wait.soon": {"zh": "稍后", "en": "a moment"},
    "wait.minutes": {"zh": "{n} 分钟", "en": "{n} min"},
    "wait.hours": {"zh": "{n} 小时", "en": "{n} h"},
    "wait.hours_minutes": {"zh": "{hours} 小时 {minutes} 分钟", "en": "{hours} h {minutes} min"},
    "error.budget": {
        "zh": "这个视频的索引或关键帧不利于随机截取，已读取 {fetched}MB，达到自适应硬上限 {limit}MB。为避免接近全量下载，任务已主动停止。",
        "en": "This video's index or keyframes aren't suited to random seeks. Read {fetched}MB and hit the {limit}MB cap. Stopped to avoid downloading the whole file.",
    },
    "error.timeout": {"zh": "截帧超时，请稍后重试，或提高 FFMPEG_TIMEOUT。", "en": "Frame extract timed out. Try again later, or raise FFMPEG_TIMEOUT."},
    "error.unreadable": {"zh": "无法读取或截取这个视频。可能是格式、远程读取或代理连接问题。{suffix}", "en": "Couldn't read or extract this video. It may be the format, the remote read, or the proxy.{suffix}"},
    "error.ffmpeg": {"zh": "\n\nffmpeg 输出：\n{excerpt}", "en": "\n\nffmpeg output:\n{excerpt}"},
    "error.no_ffmpeg": {"zh": "\n\n（未捕获到 ffmpeg 错误输出，请查看容器日志）", "en": "\n\n(No ffmpeg error output. Check the service log.)"},
    "error.failed": {"zh": "生成失败，请查看容器日志中的错误类型。", "en": "Generation failed. Check the service log for the error type."},
    "error.prefix": {"zh": "处理失败：", "en": "Failed: "},
    "error.flood": {"zh": "处理失败：Telegram 限制发送，预计还要等 ", "en": "Failed: Telegram is limiting sends, about "},
    "done.sheet": {"zh": "处理完成，缩略图已发送。", "en": "Done. The sheet was sent."},
    "sheet.filename": {"zh": "文件名", "en": "Filename"},
    "sheet.size": {"zh": "大小", "en": "Size"},
    "sheet.resolution": {"zh": "分辨率", "en": "Resolution"},
    "sheet.video": {"zh": "视频解码器", "en": "Video codec"},
    "sheet.audio": {"zh": "音频解码器", "en": "Audio codec"},
    "sheet.duration": {"zh": "时长", "en": "Duration"},
}

USER_COMMAND_KEYS = (
    "start",
    "help",
    "status",
    "setting",
    "id",
    "info",
    "checkin",
    "ad",
    "merge",
    "thumb",
)
ADMIN_COMMAND_KEYS = ("add", "del", "users", "guest", "bonus", "announce", "group", "node", "requeue")
USER_MENU_KEYS = (
    ("help", "setting", "status"),
    ("info", "checkin", "ad"),
    ("merge", "merge_cancel"),
)
ADMIN_MENU_KEYS = (
    ("users", "announce"),
    ("guest", "bonus"),
)
MENU_COMMANDS = {
    "help": "/help",
    "setting": "/setting",
    "status": "/status",
    "info": "/info",
    "checkin": "/checkin",
    "ad": "/ad",
    "merge": "/merge",
    "merge_cancel": "/merge end",
    "users": "/users",
    "announce": "/announce",
    "guest": "/guest toggle",
    "bonus": "/bonus",
    "sponsor": "/sponsor",
}
THEME_KEYS = {
    "potplayer": "theme.potplayer",
    "black_bg": "theme.black_bg",
    "white_bg": "theme.white_bg",
    "pure_image": "theme.pure_image",
    "minimal_black": "theme.minimal_black",
    "minimal_white": "theme.minimal_white",
}


def normalize_lang(lang: str | None) -> str:
    code = (lang or "").strip().lower().replace("_", "-")
    if code.startswith("en"):
        return LANG_EN
    return LANG_ZH


def t(lang: str | None, key: str, **kwargs: object) -> str:
    table = _STRINGS[key]
    template = table.get(normalize_lang(lang), table[DEFAULT_LANG])
    if not kwargs:
        return template
    return template.format(**kwargs)


def command_pairs(lang: str | None, *, include_admin: bool = False, ads_enabled: bool = True) -> tuple[tuple[str, str], ...]:
    keys = USER_COMMAND_KEYS + (ADMIN_COMMAND_KEYS if include_admin else ())
    pairs = []
    for name in keys:
        if name == "ad" and not ads_enabled:
            continue
        pairs.append((name, t(lang, f"cmd.{name}")))
    return tuple(pairs)


def menu_label(key: str, lang: str | None) -> str:
    return t(lang, f"menu.{key}")


def menu_actions() -> dict[str, str]:
    actions: dict[str, str] = {}
    for key, command in MENU_COMMANDS.items():
        for lang in LANGS:
            actions[menu_label(key, lang)] = command
    actions["合并消息"] = "/merge"
    actions["Merge"] = "/merge"
    actions["取消合并"] = "/merge cancel"
    actions["Cancel merge"] = "/merge cancel"
    return actions


def menu_rows(is_admin: bool, lang: str | None = None, *, ads_enabled: bool = True, stars_enabled: bool = False) -> tuple[tuple[str, ...], ...]:
    rows: list[tuple[str, ...]] = []
    for key_row in USER_MENU_KEYS:
        labels = []
        for key in key_row:
            if key == "ad" and not ads_enabled:
                continue
            labels.append(menu_label(key, lang))
        if labels:
            rows.append(tuple(labels))
    if stars_enabled and not is_admin:
        rows.append((menu_label("sponsor", lang),))
    if is_admin:
        for key_row in ADMIN_MENU_KEYS:
            rows.append(tuple(menu_label(key, lang) for key in key_row))
    return tuple(rows)


def theme_label(theme: str, lang: str | None) -> str:
    key = THEME_KEYS.get(theme)
    return t(lang, key) if key else theme


def delivery_label(delivery: str, lang: str | None) -> str:
    if delivery == "file":
        return t(lang, "delivery.file")
    return t(lang, "delivery.media")


def pack_label(pack: str, lang: str | None) -> str:
    if pack == "separate":
        return t(lang, "packmode.separate")
    return t(lang, "packmode.merged")


def preset_label(count: int, cols: int, rows: int, lang: str | None) -> str:
    return t(lang, "preset.frames", count=count, cols=cols, rows=rows)


def format_wait(seconds: int, lang: str | None = None) -> str:
    if seconds <= 0:
        return t(lang, "wait.soon")
    minutes = (int(seconds) + 59) // 60
    if minutes < 60:
        return t(lang, "wait.minutes", n=minutes)
    hours, rest = divmod(minutes, 60)
    if rest:
        return t(lang, "wait.hours_minutes", hours=hours, minutes=rest)
    return t(lang, "wait.hours", n=hours)


def language_buttons():
    """Inline pickers. Imported lazily so tests can use i18n without Telethon buttons."""
    from telethon import Button

    return [[
        Button.inline(LANG_LABELS[LANG_ZH], b"pick:zh"),
        Button.inline(LANG_LABELS[LANG_EN], b"pick:en"),
    ]]
