import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
import time



pytestmark = [
    pytest.mark.VRF_flow_page_changes,
    pytest.mark.test_VRF_flow_page_for_ended_flow_Custom_Filter
]
class TestVrfFlowPageForEndedFlowsCustomFilter(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-61483: GMS-18112
    Steps:
    Send traffic from the tga to tgb and kill the flow and check the ended flows in last 24HR/12HR
    Verify flows
    author: jkumar
    """

    def init(self):
        self.tg_info = {"src_tg_name": self.tgs_name[0],
                        "dst_tg_name": self.tgs_name[1],
                        "src_tg_ip": self.tgs[0],
                        "dst_tg_ip": self.tgs[1]}

    def test_VRF_Flow_Page_For_Ended_Flows_Custom_Filter_24_HR(self):
        self.sendallTraffic(src=self.tg_info["src_tg_name"], dst=self.tg_info["dst_tg_name"], tcp_ports=self.ports[:1])
        self.abortTraffic()
        end_time=int(time.time())
        start_time=end_time-86400
        logger.info("Custom Filter for 24HR and 12HR")
        out = self.GetFlowWithVrfId1(src=self.tg_info["src_tg_ip"], dst=self.tg_info["dst_tg_ip"], netpk=self.nepks[0],protocol="tcp", dest_port=self.ports[1],uptime="termCustom",start_time=start_time,end_time=end_time)
        assert_equal(out[0]["General"]["Stats"][14]["Active"],"No")
        out = self.GetFlowWithVrfId1(src=self.tg_info["src_tg_ip"], dst=self.tg_info["dst_tg_ip"], netpk=self.nepks[0],protocol="tcp", dest_port=self.ports[1], uptime="termCustom",start_time=start_time/2, end_time=end_time)
        assert_equal(out[0]["General"]["Stats"][14]["Active"], "No")



