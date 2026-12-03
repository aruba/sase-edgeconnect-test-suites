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
    pytest.mark.UIdefault100,
    pytest.mark.BGPGRGp1,
    pytest.mark.fromfirstGroup
]

class Test_ipv4_BGP_GracefulRestart_disable_UI(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo("SP2 bgp with vrrp ip 10.21.70.254. VR10, VR11 is vrrp configed with vip 10.21.70.254. Use UI to disable bgp graceful restart and check it is disabled. " )
        #self.step.genInfo(" Config SP1 static route to destination. Now SP1 has one local static to destination and one remote static to destination." )
        #self.crouter_vrrp_ip = '<redacted-ip>'
        #self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        #self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        #self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        #self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        #self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  


        
    def test_ipv4_BGP_GracefulRestart_disable_UI(self): 
        # Clean up and config bgp and vrrp
        #self.systemVxoaBGPGracefulRestartTemp() 

        # REST api to disable bgp graceful restart
        self.step.genStep(" UI to disable BGP Graceful Restart. ")
        subnet_data = {
            "graceful_restart_en": 'false',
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
        self.step.genStep(" Check bgp GR is disabled. ")
        if val10["graceful_restart_en"] == False:
            self.step.genInfo(" BGP Graceful Restart is Disabled by REST api. ")
        else:
            raise AssertionError (" BGP Graceful Restart can NOT be disabled by REST api.")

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

                
                
        
        


