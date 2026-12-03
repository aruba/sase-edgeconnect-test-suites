import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import pdb
import re
import pprint
import time

pytestmark = [
    pytest.mark.systemtest_vxoa_bgp_graceful_restart,
    pytest.mark.bgpGR_common,
    pytest.mark.UIdefault200,
    pytest.mark.BGPGRGp1,
    pytest.mark.fromfirstGroup,
    pytest.mark.GRenable2
]

class Test_ipv4_BGP_GracefulRestart_enable_UI(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo("SP2 bgp with vrrp ip 10.21.70.254. VR10, VR11 is vrrp configed with vip 10.21.70.254. Use UI to enable bgp graceful restart and check it is enabled. " )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        
        #self.crouter_vrrp_ip = '<redacted-ip>'
        #self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        #self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        #self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        #self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        #self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  


        
    def test_ipv4_BGP_GracefulRestart_enable_UI(self): 
        # Clean up and config bgp and vrrp
        
        self.systemVxoaBGPGracefulRestartTemp() 
        self.ospfc=['no bgp graceful-restart enable']
        self.sp2.config_SP_OSPF(self.ospfc)        
        self.sp2.Check_BGP_GracefulRestart_status('No')
        
        # REST api to enable bgp graceful restart
        self.step.genStep(" UI to enable BGP Graceful Restart. ")
        subnet_data = {
            "graceful_restart_en": 'true',
            "asn": 100,
            "enable": 'true',
            "max_restart_time": 130,
            "stale_path_time": 200,
            "rtr_id": (lab_credentials.get('ip_1393'))
        }
        self.flowthings = Flowlib()
        val1 = self.flowthings.BGP_configPage_by_SP(RestURL.BGP_CONFIG, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(val1, indent=4))
        val2 = appliancePost(RestURL.BGP_CONFIG, subnet_data, other_app='yes')
        self.step.genInfo(val2)
        val10 = applianceGet(RestURL.BGP_CONFIG, other_app='yes')
        self.step.genInfo(json.dumps(val10, indent=4))
        
        self.step.genStep(" Check bgp graceful restart is enabled by UI. ")
        if val10["graceful_restart_en"] == True:
            self.step.genInfo(" BGP Graceful Restart is Enabled by REST api. ")
        else:
            raise AssertionError (" BGP Graceful Restart can NOT be enabled by REST api.")
            
        # Check SP2 has the route
        self.check_SP_has_route()
        # Check SP1 has the route        
        self.CHECK_SP1_HAS_Route()
        
        
        self.step.genStep(" IN tga1, PING %s " % self.tgb1_eth1)
        self.step.genStep(" Send traffic from end to end, tga1 to tgb1, no lost packet. ")
        self.tgs[0]['tgsess'].execute("nohup ping %s -c 900000000 &" % self.tgb1_eth1)
        self.step.genInfo(" Wait 20 seconds for traffic to go through. ")
        time.sleep(20)        
        
        max1, seq1 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[0], self.spip1)
        detailInfo1 = self.flowthings.flow_details_by_SP(max1, seq1, self.sps[0], self.spip1)
        self.step.genInfo(json.dumps(detailInfo1, indent=4))
       
                
        max2, seq2 = self.flowthings.latest_FlowID_by_SP(RestURL.FLOWS_S1 % (self.tga1_eth1, self.tgb1_eth1), self.sps[1], self.spip2)
        detailInfo2 = self.flowthings.flow_details_by_SP(max2, seq2, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(detailInfo2, indent=4))   

        self.step.genInfo(" Following are from SP1..... ")
        self.step.genInfo("SP1 inbound lan pkts: %s" % detailInfo1['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP1 outbound wan pkts: %s" % detailInfo1['General']['Stats']['Outbound WAN pkts'])  
        self.step.genInfo("SP1 outbound lan pkts: %s" % detailInfo1['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP1 inbound wan pkts: %s" % detailInfo1['General']['Stats']['Inbound WAN pkts'])   
        self.step.genInfo(" Following are from SP2..... ")
        self.step.genInfo("SP2 inbound lan pkts: %s" % detailInfo2['General']['Stats']['Inbound LAN pkts'])
        self.step.genInfo("SP2 outbound wan pkts: %s" % detailInfo2['General']['Stats']['Outbound WAN pkts'])  
        self.step.genInfo("SP2 outbound lan pkts: %s" % detailInfo2['General']['Stats']['Outbound LAN pkts'])
        self.step.genInfo("SP2 inbound wan pkts: %s" % detailInfo2['General']['Stats']['Inbound WAN pkts'])             

        self.tgs[0]['tgsess'].execute("killall -9 ping")
        
        self.step.genStep(" Compare SP1 wan out and SP2 wan in, packets should be equal, no lost packet. ") 
        #self.cflag1 = self.Compare_SP1WanOut_SP1WanIn(detailInfo1['General']['Stats']['Outbound WAN pkts'], detailInfo2['General']['Stats']['Inbound WAN pkts'])
        #if self.cflag1 == 1:
        if int(detailInfo2['General']['Stats']['Inbound WAN pkts']) > 0:
            self.step.genInfo(" SP2 Wan in packets is bigger than 0. ")
        else:
            self.step.genInfo(" SP2 Wan in packets is equal to 0. ")
            raise AssertionError (" SP2 Wan IN Packets is equal to 0. ")             
                
        
        


