import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_flow_page_changes,
    pytest.mark.test_VRF_flow_page_TC3_cloudportal_traffic
]
class TestVrfFlowPagedefaultVRFwan0(SystemVrfDatapathTemp, TestCase):
    """
    GMS-19694
    Steps:
    On appliance A verify cloud portal traffic with 443 dst port in flow page
    add vrf default filter with builtin option as true
    author: shankar rajappa
    """
    def init(self):
        self.port="443"
        self.protocol="tcp"

    def test_VRF_flow_page_TC3_cloudportal_traffic(self):
        self.netpk = self.nepks[0]
        self.url = "flow?" + "nePk="+self.netpk + "&port2=" + self.port + "&ipEitherFlag=true&portEitherFlag=true&vrf1=Default&vrf2=Default&protocol=" + self.protocol + "&dscp=any&filter=all&edgeHA=false&builtIn=true&bytes=total&duration=any"
        out=self.GetFlowWithVrfId2(netpk=self.netpk,url=self.url)
        logger.info(out[0]["General"]["Route"][7])
        assert_true("Ecorg" in out[0]["General"]["Route"][7]['Application First Pkt'])

    def GetFlowWithVrfId2(self, netpk=None, url=None):
        # get specific flow details with sequence id and flow id
        self.af1 = getGmsRestSession(url)
        logger.info(self.af1)
        for flow in self.af1['flows']:
            if "Ecorg" in flow:
                id=flow[0]
                seq=flow[1]
        self.getflowurl = "flow/flowDetails2?" +"nePk="+ netpk + "&id=" + str(id) + "&seq=" + str(seq)
        self.af2 = getGmsRestSession(self.getflowurl)
        logger.info(self.af2)
        if self.af2:
            return self.af2
        else:
            return False
