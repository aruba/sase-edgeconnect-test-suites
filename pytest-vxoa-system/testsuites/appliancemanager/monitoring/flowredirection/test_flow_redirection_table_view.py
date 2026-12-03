import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.flowredirect,
    pytest.mark.test_FlowRedirectTableView
]
class TestFlowRedirectTableView(unittest.TestCase):
    """
    Verify the 'Table' view of Monitoring - Flow Redirection
    author: tzhao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_FlowRedirectTableView(self):
        self.step.genStep("Add two peers in the config")
        ips = genIpAddr(qty=2)
        self.__add_peers(ips=ips)
        self.page = FlowRedirect()
        rest_data = applianceGet(RestURL.FLOW_REDIRECTION_STATE, other_app = 'no') 
        self.step.genInfo("rest_data: %s" % rest_data) 
        rest = []
        for data in rest_data:
            self.step.genInfo("data: %s" % data)
            tmp = []
            tmp.append(data['peerIP'])
            tmp.append(data['peerIPState'])
            rest.append(tmp)

        self.step.genStep("Verify the %s Table" % self.page.el['section def_flow'])
        ftb_data = self.page.ftb.data(columns=[self.page.el['table flow_peerip'], self.page.el['table flow_state']])
        assert_true(assertRecordsEqual(ftb_data, [[ips[0], 'Unreachable'],[ips[1], 'Unreachable']]))
        assert_true(assertRecordsEqual(ftb_data, rest))

        self.step.genStep("Verify the %s Table" % self.page.el['section def_msg'])        
        mtb_data = self.page.mtb.data(columns=[self.page.el['table msg_peerip']])
        assert_true(assertRecordsEqual(mtb_data, [[ips[0]],[ips[1]]]))
        assert_true(assertRecordsEqual(mtb_data, [[rest[0][0]], [rest[1][0]]]))


        self.page.be.radiobutton(ui_name=self.page.el['radiobutton def_mbyte'], axes='preceding-sibling').set(True)
        self.step.genStep("Verify the %s Table when select '%s'" % (self.page.el['section def_flow'], self.page.el['radiobutton def_mbyte']))
        ftb_data = self.page.ftb.data(columns=[self.page.el['table flow_peerip'], self.page.el['table flow_state']])
        assert_true(assertRecordsEqual(ftb_data, [[ips[0], 'Unreachable'],[ips[1], 'Unreachable']]))

        self.step.genStep("Verify the %s Table when select '%s'" % (self.page.el['section def_msg'], self.page.el['radiobutton def_mbyte']))        
        mtb_data = self.page.mtb.data(columns=[self.page.el['table msg_peerip']])
        self.step.genInfo("ips: %s" % ips)
        assert_true(assertRecordsEqual(mtb_data, [[ips[0]],[ips[1]]]))

    def __add_peers(self, ips=None):
        self.conf = FlowRedirection()
        self.conf.be.checkbox(ui_name=self.conf.el['checkbox def_enable']).set(True)
        self.conf.tb.delete()
        for ip in ips:
            self.conf.be.button(ui_name=self.conf.el['button def_add_entry']).click(1)
            self.conf.tb.set(value={self.conf.el['table peer_ip']:ip})
        self.conf.be.button(ui_name=self.conf.el['button def_apply']).click(5)

    def tearDown(self):
        try:
            self.conf.menu.select()
            self.conf.be.checkbox(ui_name=self.conf.el['checkbox def_enable']).set(False)
            self.conf.tb.delete()
            self.conf.be.button(ui_name=self.conf.el['button def_apply']).click(5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
        
