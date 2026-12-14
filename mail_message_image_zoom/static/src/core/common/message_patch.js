import { Message } from "@mail/core/common/message";
import { patch } from "@web/core/utils/patch";
import { useFileViewer } from "@web/core/file_viewer/file_viewer_hook";

const ZOOMABLE_IMG_CLASS = "o_mail_image_zoomable";

/**
 * Build the minimal file object read by the FileViewer from an inline <img>.
 *
 * @param {HTMLImageElement} img
 */
function imageToFile(img) {
    const src = img.currentSrc || img.src;
    let name = img.alt || img.title;
    let downloadUrl = src;
    if (!src.startsWith("data:")) {
        const srcUrl = new URL(src, window.location.href);
        if (!name) {
            try {
                name = decodeURIComponent(srcUrl.pathname.split("/").pop());
            } catch {
                name = srcUrl.pathname.split("/").pop();
            }
        }
        if (srcUrl.origin === window.location.origin) {
            srcUrl.searchParams.set("download", "true");
            downloadUrl = srcUrl.href;
        }
    }
    return {
        name: name || "image",
        isImage: true,
        isViewable: true,
        defaultSource: src,
        downloadUrl,
    };
}

patch(Message.prototype, {
    setup() {
        super.setup(...arguments);
        this.inlineImageViewer = useFileViewer();
    },

    /** @param {HTMLElement} bodyEl */
    prepareMessageBody(bodyEl) {
        super.prepareMessageBody(...arguments);
        if (!bodyEl) {
            return;
        }
        for (const img of bodyEl.querySelectorAll("img")) {
            if (!img.closest("a")) {
                img.classList.add(ZOOMABLE_IMG_CLASS);
                // inline style: email bodies live in a shadow root that backend CSS does not reach
                img.style.cursor = "zoom-in";
            }
        }
    },

    /** @param {MouseEvent} ev */
    async onClick(ev) {
        // composedPath() gives the real target, also inside the shadow root of email bodies
        const target = ev.composedPath()[0];
        if (target instanceof HTMLImageElement && target.classList.contains(ZOOMABLE_IMG_CLASS)) {
            // the message body for notes, the shadow root for email bodies; never the whole page
            const scope = target.closest(".o-mail-Message-body") || target.getRootNode();
            const images = [...scope.querySelectorAll(`img.${ZOOMABLE_IMG_CLASS}`)];
            const files = images.map(imageToFile);
            this.inlineImageViewer.open(files[images.indexOf(target)], files);
            return;
        }
        return super.onClick(...arguments);
    },
});
