from api.common.loaduielements import LoadUIElements
import time

def dismissNotification():
    ui = LoadUIElements()
    ui.readUIData("Gms_ui_resources")
    for i in range(10):
        if ui.checkLocatorPresent("button_noty_release_dismiss", 1):
            ui.getLocator("button_noty_release_dismiss").click()
            time.sleep(3)
        else:
            break

def closeNotification():
    ui = LoadUIElements()
    ui.readUIData("Gms_ui_resources")
    for i in range(10):
        if ui.checkLocatorPresent("button_noty_close", 1):
            ui.getLocator("button_noty_close").click()
            time.sleep(3)
        else:
            break

def dismissGenerateNewKeyNotification():
    ui = LoadUIElements()
    ui.readUIData("Gms_ui_resources")
    for i in range(3):
        if ui.checkLocatorPresent("button_generate_new_key_close", 1):
            ui.getLocator("button_generate_new_key_close").click()
            time.sleep(3)
        else:
            break