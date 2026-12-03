import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.vrrp,
    pytest.mark.test_vrrp_detail_dialog
]
class TestVRRPDetailDialog(unittest.TestCase):
    """
    sel-788:Verify the details dialog of VRRP
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        Login().login()
        self.vrrp = VRRP()
        
    def test_VRRPDetailDialog(self):
        vrrp = self.vrrp
        self.step.genStep("Add a VRRP entry and apply")
        vrrp.tb.delete()
        vrrp.be.button(ui_name=vrrp.el['button def_add']).click()
        vrrp.tb.set(value={vrrp.el['table group_id']:random.randint(1,255), vrrp.el['table virtual_ip']:genIpAddr()[0]})
        vrrp.be.button(ui_name=vrrp.el['button def_apply']).click(1)
        vrrp.waitWaitingDialogInvisiable()
        time.sleep(30)
        vrrp.be.button(ui_name=vrrp.el['button def_refresh']).click(1)
        vrrp.waitWaitingDialogInvisiable()
        rest_data = applianceGet(RestURL.VRRP)
        self.step.genStep("Click detail icon in the table")
        vrrp.tb.select(row=1, column=vrrp.el['table details'], click=1)
        detail_dialog = vrrp.be.icon(attr=vrrp.el['icon detail_dialog'])
        assert_true(detail_dialog.is_displayed())
        for key,val in vrrp.be.dict_filter(vrrp.el,['text detail_']).items():
            self.step.genInfo("Verify '%s' is displayed." % val)
            assert_true(vrrp.be.auto_detect(element_type=key, ui_name=val, section=detail_dialog.xpath).is_displayed())
        self.step.genInfo("Verify masterip '%s' is displayed." % rest_data[0]['masterip'])
        assert_true(vrrp.be.text(ui_name=rest_data[0]['masterip'], section=detail_dialog.xpath).is_displayed())
        self.step.genInfo("Verify vmac '%s' is displayed." % rest_data[0]['vmac'])
        assert_true(vrrp.be.text(ui_name=rest_data[0]['vmac'], section=detail_dialog.xpath).is_displayed())
        self.step.genInfo("Verify master_transitions '%s' is displayed." % rest_data[0]['master_transitions'])
        assert_true(vrrp.be.text(ui_name=str(rest_data[0]['master_transitions']), section=detail_dialog.xpath).is_displayed())
        self.step.genInfo("Verify vipowner '%s' is displayed." % rest_data[0]['vipowner'])
        assert_true(vrrp.be.text(ui_name=str(rest_data[0]['vipowner']).lower(), section=detail_dialog.xpath).is_displayed())
        self.step.genStep("Click 'Close' button")
        vrrp.be.button(ui_name=vrrp.el['button close'], section=detail_dialog.xpath).click(1)
        assert_false(detail_dialog.is_displayed())
        
    def tearDown(self):
        try:
            self.vrrp.tb.delete()
            self.vrrp.be.button(ui_name=self.vrrp.el['button def_apply']).click(1)
            self.vrrp.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
