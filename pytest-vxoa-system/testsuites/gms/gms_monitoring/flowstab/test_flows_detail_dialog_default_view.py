import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.TestFlowsDetailDialogDefaultView
]
class TestFlowsDetailDialogDefaultView(unittest.TestCase):
    """
    Verify the default view of detail dialog.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.flows = FlowsTab()
        menu = Menu()
        menu.open(self.flows.menu_nav[0], self.flows.menu_nav[1])
        app = ApMgmGlobals.getAppliance()
        DynaTree().select("%s (%s)" % (app['mgmt_addr'], app['name'].upper()))
        
    def test_FlowsDetailDialogDefaultView(self):
        self.step.genStep('Verify no flow is displayed.')
        assert_true(self.flows.verifyCurrFlowsCount())
        self.step.genStep("Start ICMP traffic")
        self.tgs_icmp = createAllTgInfos()
        pinging(self.tgs_icmp[0], self.tgs_icmp[1])
        self.step.genStep("Get data from flow table")
        assert_true(self.flows.verifyCurrFlowsCount(expected=1))
        entry = self.flows.data(columns=[self.flows.el['table ip1'],self.flows.el['table port2'],self.flows.el['table ip2'],self.flows.el['table port2']])[0]
        self.step.genStep("Click detail link")
        rows = self.flows.data(exclude_orch=False, exclude_portal=False)
        row = [x for x in rows if 'icmp' in x][0]
        index = rows.index(row) + 1
        self.flows.tb.select(row=index, column=self.flows.el['table detail'],click=2)
        self.step.genStep("Verify detail dialog is displayed.")
        assert_true(self.flows.be.icon(attr=self.flows.el['icon detail_dialog']).is_displayed())
        self.step.genStep("Verify the title of flow detail dialog is correct.")
        assert_true(self.flows.be.text(ui_name=self.flows.el['text detail_dialog_title'] % (entry[0], entry[1], entry[2], entry[3])).is_displayed())
        self.step.genStep("Verify 3 tabs are displayed.")
        for val in list(self.flows.be.dict_filter(self.flows.el, ['link tab_']).values()):
            assert_true(self.flows.be.link(ui_name=val, section=self.flows.be.icon(attr=self.flows.el['icon detail_dialog']).xpath).is_displayed())
        self.step.genStep('Verify buttons "%s" and "%s" are displayed and enabled.' % (self.flows.el['button close'], self.flows.el['button def_refresh']))
        for val in list(self.flows.be.dict_filter(self.flows.el, ['button close', 'button def_refresh']).values()):
            assert_true(self.flows.be.button(ui_name=val, section=self.flows.be.icon(attr=self.flows.el['icon detail_btn']).xpath).is_displayed())
            assert_true(self.flows.be.button(ui_name=val, section=self.flows.be.icon(attr=self.flows.el['icon detail_btn']).xpath).is_enabled())
        self.step.genStep('Click on Refresh button. Verify data is updated.')
        orig_flow_detail = self.flows.getFlowDetail()
        refresh_btn = self.flows.be.button(ui_name=self.flows.el['button def_refresh'], section=self.flows.be.icon(attr=self.flows.el['icon detail_btn']).xpath)
        refresh_btn.click(1)
        self.flows.be.wait(10).until(self.flows.be.ec.element_to_be_clickable(refresh_btn.xpath))
        aft_flow_detail = self.flows.getFlowDetail()
        assert_true(orig_flow_detail != aft_flow_detail)
        self.step.genStep("Close Flow Detail Dialog")
        self.flows.be.button(ui_name=self.flows.el['button close'], section=self.flows.be.icon(attr=self.flows.el['icon detail_btn']).xpath).click(2)
        self.step.genStep("Verify the detail dialog is closed.")
        assert_false(self.flows.be.icon(attr=self.flows.el['icon detail_dialog']).is_displayed())
        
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
