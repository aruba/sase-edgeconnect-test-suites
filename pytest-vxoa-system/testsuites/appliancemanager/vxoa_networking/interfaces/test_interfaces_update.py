import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.interfaces,
    pytest.mark.test_interfaces_update
]
class TestInterfacesUpdate(unittest.TestCase):
    """
    Verify interfaces data after clicking on 'Apply'/'Cancel' buttons
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.inf = ConfInterfaces()
        
    def __verifyApplyCancel(self, button):
        self.step.genStep("Change MTU")
        mtu_new = str(random.choice(list(range(700, int(self.mtu_orig))) + list(range(int(self.mtu_orig)+1, 9001))))
        self.inf.htb.set(row=self.inf_name, value={self.inf.el['table mtu']:mtu_new})
        self.step.genStep("Verify buttons status")
        assert_true(self.inf.be.button(ui_name=self.inf.el["button def_apply"]).is_enabled())
        assert_true(self.inf.be.button(ui_name=self.inf.el["button def_cancel"]).is_enabled())
        self.step.genStep("Click on %s button" % button)
        self.inf.be.button(ui_name=self.inf.el["button def_" + button]).click(3)
        msg = self.inf.be.icon(attr=self.inf.be.el['common_element']['icon global_msg']).text
        self.inf.waitWaitingDialogInvisiable()
        self.step.genStep("Verify buttons status")
        assert_false(self.inf.be.button(ui_name=self.inf.el["button def_apply"]).is_enabled())
        assert_false(self.inf.be.button(ui_name=self.inf.el["button def_cancel"]).is_enabled())
        inf_webui = self.inf.htb.data()
        inf_rest = self.inf.parseInterfacesRest(applianceGet(RestURL.NETWORK_INTERFACES))[0]
        self.step.genInfo("Verify new MTU in WebUI and apply message")
        if button == "apply":
            assert_equal(inf_webui[self.row][7], mtu_new)
            assert_equal(msg, self.inf.el["text apply_msg"])
        else:
            assert_equal(inf_webui[self.row][7], self.mtu_orig)
        self.step.genStep("Verify interfaces data")
        self.step.genInfo("WebUI: %s. RestAPI: %s." % (inf_webui, inf_webui))
        assert_true(assertRecordsEqual(inf_webui, inf_webui))
    
    def test_InterfacesUpdate(self):
        self.step.genStep("Get interfaces data before changes")
        inf_rest_orig = self.inf.parseInterfacesRest(applianceGet(RestURL.NETWORK_INTERFACES))[0]
        inf_webui_orig = self.inf.htb.data()
        self.step.genInfo("WebUI: %s. RestAPI: %s." % (inf_webui_orig,inf_rest_orig))
        assert_true(assertRecordsEqual(inf_webui_orig,inf_rest_orig))
        self.inf_name = self.drive_data["interfaces_name"][3]
        self.row = list(map(list, list(zip(*inf_webui_orig))))[0].index(self.inf_name)
        self.mtu_orig = inf_webui_orig[self.row][7]
        
        self.step.genStep("Verify the function of 'Cancel' button")
        self.__verifyApplyCancel("cancel")
        
        self.step.genStep("Verify the function of 'Apply' button")
        self.__verifyApplyCancel("apply")
        
    def tearDown(self):
        try:
            time.sleep(10)
            self.inf.htb.set(row=self.inf_name, value={self.inf.el['table mtu']:self.mtu_orig})
            self.inf.be.button(ui_name=self.inf.el["button def_apply"]).click(3)
            self.inf.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
