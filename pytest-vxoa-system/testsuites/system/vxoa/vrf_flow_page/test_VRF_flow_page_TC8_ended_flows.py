import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_flow_page_changes,
    pytest.mark.test_VRF_Flow_Page_For_Ended_Flows
]
class TestVrfFlowPageForEndedFlows(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-61482: GMS-18112
    Steps:
    Send traffic from the tga to tgb and kill the flow and check the ended flows in last 5M
    Verify flows
    author: jkumar
    """

    def init(self):
        self.tg_info = {"src_tg_name": self.tgs_name[0],
                        "dst_tg_name": self.tgs_name[1],
                        "src_tg_ip": self.tgs[0],
                        "dst_tg_ip": self.tgs[1]}

    def test_VRF_Flow_Page_For_Ended_Flows(self):
        self.sendallTraffic(src=self.tg_info["src_tg_name"], dst=self.tg_info["dst_tg_name"], tcp_ports=self.ports[:1])
        self.abortTraffic()
        out=self.GetFlowWithVrfId1(src=self.tg_info["src_tg_ip"], dst=self.tg_info["dst_tg_ip"],netpk=self.nepks[0],protocol="tcp",nouptime=True,dest_port=self.ports[1])
        #logger.info(type(out))
        #logger.info(out[0]["General"]["Stats"][14]["Active"])
        assert_equal(out[0]["General"]["Stats"][14]["Active"],"No")


