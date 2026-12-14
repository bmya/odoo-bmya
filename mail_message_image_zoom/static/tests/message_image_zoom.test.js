import {
    click,
    contains,
    defineMailModels,
    openFormView,
    start,
    startServer,
} from "@mail/../tests/mail_test_helpers";
import { describe, test } from "@odoo/hoot";

describe.current.tags("desktop");
defineMailModels();

const PIXEL =
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==";

test("click on an inline image of a note opens the file viewer", async () => {
    const pyEnv = await startServer();
    const partnerId = pyEnv["res.partner"].create({ name: "Zoom partner" });
    pyEnv["mail.message"].create({
        body: `<p>Mira esto:</p><p><img alt="first.png" src="${PIXEL}"/><img alt="second.png" src="${PIXEL}"/></p><p><a href="https://www.odoo.com"><img alt="linked.png" src="${PIXEL}"/></a></p>`,
        model: "res.partner",
        res_id: partnerId,
        message_type: "comment",
    });
    await start();
    await openFormView("res.partner", partnerId);
    await contains(".o-mail-Message-body img.o_mail_image_zoomable", { count: 2 });
    await contains(".o-mail-Message-body a img:not(.o_mail_image_zoomable)");
    await click(".o-mail-Message-body img[alt='second.png']");
    await contains(".o-FileViewer");
    await contains(".o-FileViewer-header", { text: "second.png" });
    // both inline images are browsable inside the viewer
    await contains(".o-FileViewer-navigation[aria-label='Previous']");
});

test("the file viewer only browses the images of the clicked message", async () => {
    const pyEnv = await startServer();
    const partnerId = pyEnv["res.partner"].create({ name: "Zoom partner" });
    for (const name of ["one.png", "two.png"]) {
        pyEnv["mail.message"].create({
            body: `<p><img alt="${name}" src="${PIXEL}"/></p>`,
            model: "res.partner",
            res_id: partnerId,
            message_type: "comment",
        });
    }
    await start();
    await openFormView("res.partner", partnerId);
    await contains(".o-mail-Message-body img.o_mail_image_zoomable", { count: 2 });
    await click(".o-mail-Message-body img[alt='one.png']");
    await contains(".o-FileViewer-header", { text: "one.png" });
    await contains(".o-FileViewer-navigation", { count: 0 });
});
