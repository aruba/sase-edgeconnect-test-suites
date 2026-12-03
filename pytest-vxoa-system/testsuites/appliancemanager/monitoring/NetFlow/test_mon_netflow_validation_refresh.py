import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.netflow,
    pytest.mark.test_mon_netflow_valid_refresh
]
class TestMonnetflowValidrefresh(unittest.TestCase):
    """
    sel-794:validation for "refresh" button
    author: zzhou
    """
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = MonNetflow()
        
    def com_data(self):
        self.step.genStep("Get the data when the page open")
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click()

        self.step.genStep("get the restapi data from url")
        app_data = applianceGet(RestURL.NETFLOWSTAT, other_app = 'no')
        app_flow = str(app_data['flow_count'])
        app_gram = str(app_data['packet_count'])
        rest_ipfix_flow = str(app_data['ipfix_data_flow_count'])
        rest_ipfix_data = str(app_data['ipfix_data_pkt_count'])
        rest_ipfix_temp = str(app_data['ipfix_tmplt_pkt_count'])
        
        flow_data = self.page.be.icon(attr=self.page.el['icon flowcount']).text
        gram_data = self.page.be.icon(attr=self.page.el['icon packetcount']).text
        
        assert_equal(flow_data,app_flow)
        assert_equal(gram_data,app_gram)
        
        ipfix_flow_data = self.page.be.icon(attr=self.page.el['icon ipfix_flow']).text
        ipfix_temp =  self.page.be.icon(attr=self.page.el['icon ipfix_temp']).text
        ipfix_data_export = self.page.be.icon(attr=self.page.el['icon ipfix_data_export']).text
        
        assert_equal(ipfix_flow_data,rest_ipfix_flow)
        assert_equal(rest_ipfix_data,ipfix_data_export)
        assert_equal(rest_ipfix_temp,ipfix_temp)

    def test_monnetflowvalidrefresh(self):
        self.com_data()
        self.step.genStep("creat a flow and after 2 minutes check the result")
        self.tgs = createAllTgInfos()
        sendTrafficsOnPortsByIperf(self.tgs[0], self.tgs[1], ["21"])
        time.sleep(120)
        abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
        self.step.genStep("check the refresh button status")
        assert_true(self.page.be.text(ui_name=self.page.el['text 2min_refresh_msg']).is_displayed())
        time.sleep(20)
        self.step.genStep("check the data and restapi")
        self.com_data()    
        
    def tearDown(self):
        try:
            abortSendTrafficsByIperf(self.tgs[0], self.tgs[1])
            clearAllTgInfos(self.tgs)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
