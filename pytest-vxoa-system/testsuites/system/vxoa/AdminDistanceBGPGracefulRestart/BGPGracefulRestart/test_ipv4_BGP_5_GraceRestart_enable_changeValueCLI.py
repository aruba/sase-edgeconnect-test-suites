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
    pytest.mark.bgpGR_mini_regression,
    pytest.mark.systemtest_vxoa_bgp_graceful_restart,
    pytest.mark.CLIGRchange1,
    pytest.mark.BGPGRGp1,
    pytest.mark.fromfirstGroup
]

class Test_ipv4_BGP_GracefulRestart_enable_change_Value_CLI(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP2 bgp with vrrp ip 10.21.70.254. VR10, VR11 is vrrp configed with vip 10.21.70.254. Use cli to change vrrp values." )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        
        #self.crouter_vrrp_ip = '<redacted-ip>'
        #self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        #self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        #self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        #self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        #self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  


        
    def test_ipv4_BGP_GracefulRestart_enable_change_Value_CLI(self): 
        # Clean up and config bgp and vrrp
        self.systemVxoaBGPGracefulRestartTemp()  
                
        # Get the current value 
        self.step.genStep(" Get the current Max_restart_time and Stale_path_time. ")
        bgpsD = self.sp2.Show_BGP_Summary()
        if bgpsD['Max_restart_time'] == '120' and bgpsD['Stale_path_time'] == '150':
            self.step.genInfo(" BGP Graceful Restart is Enabled by CLI, default Max_restart_time: %s, Stale_path_time: %s" % (bgpsD['Max_restart_time'], bgpsD['Stale_path_time']))
        
        # Change values
        self.step.genStep(" Change Max_restart_time to 200 and Stale_path_time to 300. ")
        self.ospfc=['bgp graceful-restart stale-path-time 300', 'bgp graceful-restart max-restart-time 200' ]
        self.sp2.config_SP_OSPF(self.ospfc) 
        self.step.genStep(" Check the Max_restart_time is 200 and Stale_path_time is 300. ")
        y = 0
        while y < 10:
            time.sleep(5)        
            bgpsD =self.sp2.Show_BGP_Summary()
            if bgpsD['Max_restart_time'] == '200' and bgpsD['Stale_path_time'] == '300':
                self.step.genInfo(" CLI success changing BGP GR values.")
                y = 100
            else:
                self.step.genInfo(" CLI fails to change BGP GR values yet.")
                y = y+1
                
        if y != 100:        
            raise AssertionError(" CLI fails to change BGP GR values.")
            
        # Check SP2 has the route
        self.check_SP_has_route()
        # Check SP1 has the route        
        self.CHECK_SP1_HAS_Route()         
            
        self.step.genStep(" IN tga1, PING %s " % self.tgb1_eth1)
        self.step.genStep(" Send traffic from end to end, tga1 to tgb1, no lost packet. ")
        self.tgs[0]['tgsess'].execute("nohup ping %s -c 20 &" % self.tgb1_eth1)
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
        
        self.step.genStep(" Compare SP1 wan out and SP2 wan in, check no lost packets. ")
        self.cflag1 = self.Compare_SP1WanOut_SP1WanIn(detailInfo1['General']['Stats']['Outbound WAN pkts'], detailInfo2['General']['Stats']['Inbound WAN pkts'])
        if self.cflag1 == 1:
            self.step.genInfo(" SP1 Wan out packets is equal to SP2 Wan in packets. ")
        else:
            self.step.genInfo(" SP1 Wan out packets is not equal to SP2 Wan in packets. ")
            assert_equal(self.cflag1, 1)

                
                
        
        


