import pytest
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_packet_capture
]
class TestTechSupportPacketCapture(unittest.TestCase):
    """
    Verify 'Packet Capture' works correctly in Tech Support tab
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.ts = TechSupport()
        self.ts.el = self.ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(self.ts.menu_nav[0],self.ts.menu_nav[1])
        self.sp1 = ApMgmGlobals.getAppliance()
        self.sp2 = ApMgmGlobals.getOtherAppliance()
        self.sp1session = ApplianceSession(self.sp1)
        self.sp2session = ApplianceSession(self.sp2)
        self.tgs = createAllTgInfos()
        
    def __verifyPacketCapture(self, traffic=False):
        self.ts.be.button(ui_name=self.ts.el['button packet_capture']).click(1)
        assert_true(self.ts.be.icon(attr=self.ts.el['icon dialog']).is_displayed())
        self.ts.be.button(ui_name=self.ts.el['button run'], section=self.ts.el['section packet_capture']).click(1)
        self.step.genStep("Verify Progress Bar")
        assert_true(self.ts.be.icon(attr=self.ts.el['icon tcpdump_bar']).is_displayed())
        assert_true(self.ts.be.icon(attr=self.ts.el['icon tcpdump_cancel']).is_displayed())
        if traffic:
            pinging(self.tgs[0], self.tgs[1])
            time.sleep(15)
            pingAbort(self.tgs[0])
        if self.ts.be.icon(attr=self.ts.el['icon tcpdump_bar']).is_displayed():
            self.ts.be.icon(attr=self.ts.el['icon tcpdump_cancel']).click(10)
        assert_false(self.ts.be.icon(attr=self.ts.el['icon tcpdump_bar']).is_displayed())
        assert_false(self.ts.be.icon(attr=self.ts.el['icon tcpdump_cancel']).is_displayed())
        self.step.genStep("Click Refresh button and verify table")
        self.ts.be.button(ui_name=self.ts.el['button update']).click(3)
        table = self.ts.tb.data(columns=[self.ts.el['table hdr_host'],self.ts.el['table hdr_file']])
        uifile1 = [x for x in table if self.sp1['name'].upper() in x][0][1]
        uifile2 = [x for x in table if self.sp2['name'].upper() in x][0][1]
        clifile1 = showDumpFile(self.sp1session, 'tcpdump')
        clifile2 = showDumpFile(self.sp2session, 'tcpdump')
        self.ts.tb.delete()
        assert_true(uifile1 in clifile1)
        assert_true(uifile2 in clifile2)
        
    def test_TechSupportPacketCapture(self):
        self.step.genStep("Select all appliances")
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        self.step.genStep("Switch to TCP Dump view")
        self.ts.be.text(ui_name=self.ts.el['text view_tcpdump'], section=self.ts.el['section view_file']).click(1)
        self.ts.tb.delete()
        self.step.genStep("Start TCP Dump without traffic")
        self.__verifyPacketCapture()
        self.step.genStep("Start TCP Dump with traffic")
        self.__verifyPacketCapture(traffic=True)
    def tearDown(self):
        try:
            clearAllTgInfos(self.tgs)
            self.sp1session.close()
            self.sp2session.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
