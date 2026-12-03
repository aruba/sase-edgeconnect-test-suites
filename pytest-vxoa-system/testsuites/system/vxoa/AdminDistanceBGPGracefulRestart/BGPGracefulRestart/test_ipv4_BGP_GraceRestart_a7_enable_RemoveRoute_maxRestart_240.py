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
    pytest.mark.maxRestart240,
    pytest.mark.rebootBoth1
]

class Test_ipv4_BGP_GracefulRestart_enable_reboot_master_maxRestart_240(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" Config max restart time 240 seconds, reboot master and slave, check SP2 should keept this route more than 240 seconds, not less than 240." )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        #self.appliance_vrrp_ip = ' <redacted-ip>'
        #self.crouter_vrrp_ip = '<redacted-ip>'
        #self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        self.crouter_vrrp_ip = self.sp2lan0 + '.' +'254'
        self.step.genInfo(self.crouter_vrrp_ip)
        self.crouter_vrrp_ip_to_tg = self.tgb1Eth1 + '.' + '254'
        self.step.genInfo(self.crouter_vrrp_ip_to_tg)



        self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  


        
    def test_ipv4_BGP_GracefulRestart_enable_reboot_master_maxRestart_240(self): 

        self.systemVxoaBGPGracefulRestartTemp()

        #Enable BGP Graceful Restart in ECVB
        #self.step.genStep(" Default value for max-restart-time to 120 and stale-path-time to 150. ")
        #self.ospfc=['bgp graceful-restart enable', 'bgp graceful-restart stale-path-time 150', 'bgp graceful-restart max-restart-time 120']
        #self.sp2.config_SP_OSPF(self.ospfc)
        #self.sp2.Check_BGP_GracefulRestart_status('Yes')

        self.step.genStep(" UI to change max-restart-time to 240 and stale-path-time to 300. ")
        subnet_data = {
            "graceful_restart_en": 'true',
            "asn": 100,
            "enable": 'true',
            "max_restart_time": 240,
            "stale_path_time": 300,
            "rtr_id": (lab_credentials.get('ip_1393'))
        }        
        
        val2 = appliancePost(RestURL.BGP_CONFIG, subnet_data, other_app='yes')
        self.step.genInfo(val2)
        
        self.step.genStep(" Check max_restart_time is 240. ")
        val1 = self.flowthings.BGP_configPage_by_SP(RestURL.BGP_CONFIG, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(val1, indent=4))
      
        if val1["max_restart_time"] == 240:
            self.step.genInfo(" The new max_restart_time %s is set correctly by REST api" % val1["max_restart_time"])
        else:
            raise AssertionError(" The new max_restart_time %s is not set correctly by REST api" % val1["max_restart_time"])    


        self.step.genStep(" Reset BGP to re-established because Graceful Restart value change . ")        
        self.Reset_BGP()
        self.sp2.Check_BGP_GracefulRestart_status('Yes')


            
        # Check SP2 have the bgp route.         
        self.check_SP_has_route()                
        # Check SP1 has the route
        self.CHECK_SP1_HAS_Route()            
                        

        # reboot VR10. 
        self.step.genStep(" Reboot VR10 the vrrp master and reboot VR11. ")
        self.Reboot_VR_master()
        self.Reboot_VR_backup()   
        self.step.genInfo(" Wait 30 seconds for VR10 and VR11 to real reboot. ")
        time.sleep(30)            
        
        self.step.genStep(" Start counting max_restart_time ....... ")
        startT = time.time()


        
        z=0
        while z < 500:
      
            time.sleep(1)
            self.step.genInfo(" ======================================================= ")
            self.step.genInfo('z value: %s' % z)
            flag1 = self.sp1.Show_Subnet_Dump(self.crouterVRRPtoTG_with_zero, countPerSec=True)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" Not find %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)
                z = 200
                self.step.genStep(" Stop counting max_restart_time for SP1 ....... ")
                endTsp1 = time.time()
                break
            else:
                z = z+1
                self.step.genInfo(" Found %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)        
        
        howlongsp1 = endTsp1 - startT
        self.step.genInfo(" Elapse time of SP1 remove the route: %s" % howlongsp1)   
 
        
        y=0
        while y < 500:
      
            time.sleep(1)
            self.step.genInfo(" ======================================================= ")
            self.step.genInfo('y value: %s' % y)
            flag1 = self.sp2.Show_Subnet_Dump(self.crouterVRRPtoTG_with_zero, countPerSec=True)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" Not find %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)
                y = 100
                self.step.genStep(" Stop counting max_restart_time ....... ")
                endT = time.time()
                break
            else:
                y = y+1
                self.step.genInfo(" Found %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)        
        
        howlong = endT - startT
        self.step.genInfo(" Elapse time of SP2 remove the route: %s" % howlong)   
        self.step.genInfo(" Elapse time of SP1 remove the route: %s" % howlongsp1) 
        
        self.step.genInfo(" Wait 1 minutes for both VR10 and VR11 to reboot. ")
        time.sleep(60)            
        

        if y != 100:
            self.step.genInfo(" After 240 seconds, route is still in SP2. It should be removed. ")
            raise AssertionError(" After 240 seconds, route is still in SP2. It should be removed. ")
        else:
            self.step.genInfo(" After %s seconds, route is removed in SP2." % howlong)   
                        
        
        if howlong >= 240 and z == 200:
            self.step.genInfo(" Route is removed about 240 seconds the max_restart_time value, it is correct. ")
            self.step.genInfo(" Route is withdrawed from SP1 correctly. ")
        elif howlong <= 120 or z != 200:
            self.step.genInfo(" Route should not be removed less than 240 seconds in SP2. Or router is not removed from SP1. ") 
            raise AssertionError(" Route should not be removed less than 240 seconds in SP2. Or router is not removed from SP1. ")                                     
        
        #self.spsessions[1] = self.RebootSP2()   
                
 
    def tearDown(self):
        #self.__check_pings
        #self.__cleanup_Overlay
        #self.ospfc=['no system router rtr4 ip %s label' % self.sp2_wan0]
        #self.sp2.config_SP_OSPF(self.ospfc)
        #self.ospfc=['no system router rtr4 ip %s label' % self.sp1_wan0]
        #self.sp1.config_SP_OSPF(self.ospfc)
        #self.ospfc=['no system router rtr5 ip %s label' % self.sp1_wan1]
        #self.sp1.config_SP_OSPF(self.ospfc)
        
                
        #self.ospfc=['no bgp graceful-restart enable', 'no bgp asn 1000', 'no bgp neighbor %s ' % self.crouter_vrrp_ip, 'bgp disable']
        #self.sp2.config_SP_OSPF(self.ospfc)
        
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        #self.spsessions[1].close()    


                
                

