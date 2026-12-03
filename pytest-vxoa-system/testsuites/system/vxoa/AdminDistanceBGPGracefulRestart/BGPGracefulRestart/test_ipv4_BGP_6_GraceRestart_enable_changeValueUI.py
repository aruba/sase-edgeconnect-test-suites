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
    pytest.mark.UIchange1,
    pytest.mark.BGPGRGp1,
    pytest.mark.fromfirstGroup
]

class Test_ipv4_BGP_GracefulRestart_enable_change_Value_UI(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP2 bgp with vrrp ip 10.21.70.254. VR10, VR11 is vrrp configed with vip 10.21.70.254. Use UI to change vrrp values." )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        
        #self.crouter_vrrp_ip = '<redacted-ip>'
        #self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        #self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        #self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        #self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        #self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  


        
    def test_ipv4_BGP_GracefulRestart_enable_change_Value_UI(self): 
        # Clean up and config bgp and vrrp
        '''
        self.systemVxoaBGPGracefulRestartTemp() 
        self.ospfc=['no bgp graceful-restart enable']
        self.sp2.config_SP_OSPF(self.ospfc)        
        self.sp2.Check_BGP_GracefulRestart_status('No')
        '''
        # REST api to enable bgp graceful restart
        self.step.genStep(" UI to change max_restart_time to 130 and stale_path_time to 200. ")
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
        #self.step.genInfo("Above is using my Rest get function. =============================")
        val2 = appliancePost(RestURL.BGP_CONFIG, subnet_data, other_app='yes')
        self.step.genInfo(val2)
        #self.step.genInfo("Above is using their appliancePost function. ==============================")
        val10 = applianceGet(RestURL.BGP_CONFIG, other_app='yes')
        self.step.genInfo(json.dumps(val10, indent=4))
        
        self.step.genInfo(" Check max_restart_time is 130 and stale_path_time is 200. ")
        if val10["graceful_restart_en"] == True:
            self.step.genInfo(" BGP Graceful Restart is Enabled by REST api. ")
        else:
            raise AssertionError (" BGP Graceful Restart can NOT be enabled by REST api.")
        if val10["stale_path_time"] == 200:
            self.step.genInfo(" The new stale_path_time  %s is set correctly by REST api" %  val10["stale_path_time"])   
        else:
            raise AssertionError(" The new stale_path_time %s is not set correctly by REST api" % val10["stale_path_time"])
        if val10["max_restart_time"] == 130:
            self.step.genInfo(" The new max_restart_time %s is set correctly by REST api" % val10["max_restart_time"])
        else:
            raise AssertionError(" The new max_restart_time %s is not set correctly by REST api" % val10["max_restart_time"])     

        '''
        # Check SP2 has the route
        self.check_SP_has_route()
        # Check SP1 has the route        
        self.CHECK_SP1_HAS_Route()         
            
        self.step.genStep(" IN tga1, PING %s " % self.tgb1_eth1)
        self.step.genStep(" Send traffic from end to end, tga1 to tgb1, no lost packet. ")
        self.tgs[0]['tgsess'].execute("nohup ping %s -c 900000000 &" % self.tgb1_eth1)
        
        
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
        '''

    def tearDown(self):
        #self.__cleanup_ping()
        #self.__cleanup_Overlay(self.ol)
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr5 ip %s label' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router bgp 1000']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc5 = ['config t', 'no router bgp 1000']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)

        self.ospfc = ['no bgp graceful-restart enable', 'no bgp asn 100', 'no bgp 1000',
                      'no bgp neighbor %s ' % self.crouter_vrrp_ip, 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
            
            
            
            
            
            
            
            
            
            
                
                
        
        


