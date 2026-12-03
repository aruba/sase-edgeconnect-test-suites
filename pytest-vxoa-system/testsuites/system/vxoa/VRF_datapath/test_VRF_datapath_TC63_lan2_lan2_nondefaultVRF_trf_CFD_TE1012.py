import pytest
import re
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC63_lan2_lan2_nondefaultVRF_trf_CFD_TE1012
]
class TestVrfDatapathNondefaultVRFLan2Lan2Trf(SystemVrfDatapathTemp, TestCase):
    """
    Steps:
    Set lan2 interface with nondefault vrf on appliance A and B
    Add a label and firewall zone to lan interfaces on both sides
    send tcp traffic from tg behind appliance A to tg behind appliance B using iperf3
    Verify Flows.
    Performance -> Application Performance -> Client Packet Retransmission Count -> 'Value'
    compare it with retransmission value present in iperf result
    author: D.Daneswari
    """
    def init(self):
        self.tg_info = {"src_tg_name": self.tgs_name[4],
                        "dst_tg_name": self.tgs_name[5],
                        "src_tg_ip": self.tgs[4],
                        "dst_tg_ip": self.tgs[5]}
        self.iperf3_port = "5001"

    def test_VRF_datapath_TC63_lan2_lan2_nondefaultVRF_trf_CFD_TE1012(self):

        tgs_name = [self.tg_info["src_tg_name"], self.tg_info["dst_tg_name"]]
        tgs = createSpecificTgInfos(tgs_name, 'full', ssh_private_key=None)
        self.traffic_client_sess = tgs[0]['tgsess']
        self.traffic_server_sess = tgs[1]['tgsess']
        #src_ip = tgs[0]['datapath_ip']
        #dst_ip = tgs[1]['datapath_ip']
        logging.info("Running iperf3 tcp server")
        self.traffic_server_sess.execute('nohup iperf3 -s -p ' + self.iperf3_port)
        time.sleep(2)
        #iperf3 -c <redacted-ip> -i 1 -f m -t 60 -p 5001 -b 300m
        logging.info("Running iperf3 tcp client")
        iperf3_result = self.traffic_client_sess.execute('iperf3 -c '+ self.tg_info['dst_tg_ip'] +' -i 1 -f m -t 60 -p '+self.iperf3_port+' -b 300m')
        logging.info("Iperf3 result" + str(iperf3_result))
        retry_pkts = re.search(".*sender", iperf3_result).group().split()[-2]
        logging.info("Retry pkts count from iperf3: " +str(retry_pkts))
        expected_flow_details_sp =[
            {'section': 'Performance',
             'sub_section': 'Application Performance',
             'flow_field': 'Client Packet Retransmission Count',
             'value': retry_pkts
             }]
        time.sleep(5)
        self.flow_count = 2
        self.flow_index = 1
        assert_true(self.verifyFlowDetail(src_ip=self.tg_info["src_tg_ip"], dst_ip=self.tg_info["dst_tg_ip"], sp=self.sp2,port=self.iperf3_port, multiple_details=True,expected_flow_details=expected_flow_details_sp, ended_flow=True))

    def tearDown(self):
        self.traffic_client_sess.execute("sudo killall -9 iperf3")
        self.traffic_server_sess.execute("sudo killall -9 iperf3")
        self.traffic_client_sess.close()
        self.traffic_server_sess.close()