import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.TestCurrentFlowsDetailDialogDefaultView,
    pytest.mark.skip()
]
class TestCurrentFlowsDetailDialogDefaultView(unittest.TestCase):
    """
    Verify the default view of Detail dialog.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_currentFlowsDetailDialogDefaultView(self):
        cf = CurrentFlows()
        self.step.genStep('Verify no flow is displayed.')
        assert_true(cf.verifyCurrFlowsCount())
        self.step.genStep("Start ICMP traffic")
        self.tgs_icmp = createAllTgInfos()
        pinging(self.tgs_icmp[0], self.tgs_icmp[1])
        self.step.genStep("Get data from flow table")
        assert_true(cf.verifyCurrFlowsCount(3,5,1))
        entry = cf.tb.data(columns=[cf.el['table def_ip1'], cf.el['table def_port1'], cf.el['table def_ip2'], cf.el['table def_port2']])[0]
        self.step.genStep("Click detail link")
        cf.tb.select(row=1, column=cf.el['table def_detail'], click=2)
        self.step.genStep("Verify detail dialog is displayed.")
        assert_true(cf.be.icon(attr=cf.el['icon detail_dialog']).is_displayed())
        self.step.genStep("Verify the title of flow detail dialog is correct.")
        assert_true(cf.be.text(ui_name=cf.el['text detail_dialog_title'] % (entry[0], entry[1], entry[2], entry[3])).is_displayed())
        self.step.genStep("Verify 3 tabs are displayed.")
        for val in list(cf.be.dict_filter(cf.el, ['link tab_']).values()):
            assert_true(cf.be.link(ui_name=val).is_displayed())
        self.step.genStep('Verify buttons "%s" and "%s" are displayed and enabled.' % (cf.el['button close'], cf.el['button refresh']))
        for val in list(cf.be.dict_filter(cf.el, ['button close', 'button refresh']).values()):
            assert_true(cf.be.button(ui_name=val, section=cf.be.icon(attr=cf.el['icon detail_btn']).xpath).is_displayed())
            assert_true(cf.be.button(ui_name=val, section=cf.be.icon(attr=cf.el['icon detail_btn']).xpath).is_enabled())
        self.step.genStep('Click on Refresh button. Verify data is updated.')
        orig_flow_detail = cf.getFlowDetail()
        refresh_btn = cf.be.button(ui_name=cf.el['button refresh'], section=cf.be.icon(attr=cf.el['icon detail_btn']).xpath)
        refresh_btn.click(1)
        cf.be.wait(10).until(cf.be.ec.element_to_be_clickable(refresh_btn.xpath))
        aft_flow_detail = cf.getFlowDetail()
        assert_true(orig_flow_detail != aft_flow_detail)
        self.step.genStep("Close Flow Detail Dialog")
        cf.be.button(ui_name=cf.el['button close'], section=cf.be.icon(attr=cf.el['icon detail_btn']).xpath).click(2)
        self.step.genStep("Verify the detail dialog is closed.")
        assert_false(cf.be.icon(attr=cf.el['icon detail_dialog']).is_displayed())
        
    def tearDown(self):
        try:
            self.step.genStep("Stop ICMP traffic")
            pingAbort(self.tgs_icmp[0])
            clearAllTgInfos(self.tgs_icmp)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
