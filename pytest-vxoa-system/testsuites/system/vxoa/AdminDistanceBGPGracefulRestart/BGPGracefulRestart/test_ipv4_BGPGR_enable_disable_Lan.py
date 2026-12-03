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
    pytest.mark.sp2Lan0Disable,
    pytest.mark.fromsecondGroup
]

class Test_ipv4_BGPGR_enable_disable_Lan(SystemVxoaBGPGracefulRestart, TestCase):
    """
    VXOA-: 
    author: cchao
    """
    def init(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        #self.step.genInfo(" TestCase: ospf_tunnel_remtLearn_advertizeOut_Metric_ChkNoTagRoute.py " )
        self.step.genInfo(" SP2 BGP with Graceful Restart enabled, disable Lan subnet share, check SP1 doesn't have this route any more, but SP2 still has this route." )
        self.step.genInfo(" SP2 and SP1 both have tgb1_eth1 route." )
        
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


        
    def test_ipv4_BGPGR_enable_disable_Lan(self): 
        # Clean up and config bgp and vrrp
        self.systemVxoaBGPGracefulRestartTemp()     
        #self.sp2.Check_BGP_GracefulRestart_status('Yes')
        

        # Check SP1 has the route  
        self.step.genStep(" Check SP1 has the destination route before disable SP2 auto-subnet. ")        
        self.CHECK_SP1_HAS_Route()
        self.step.genStep(" Check SP1 has the SP2 lan0, lan1, lan2 routes in route table. ")
        self.checkSP2Lan0_inSP1RouteTable()
        self.checkSP2Lan1_inSP1RouteTable()
        self.checkSP2Lan2_inSP1RouteTable()
      
        self.step.genStep(" Disable auto-subnet in SP2. ")
        self.ospfc=['system auto-subnet add-local-lan disable']
        self.sp2.config_SP_OSPF(self.ospfc) 
        
        # Check SP2 still has this route     
        self.step.genStep(" Check SP2 still has the route after disable SP2 auto-subnet.")
        self.check_SP_has_route()
        
        # Check SP1 doesn't have this route any more
        self.step.genStep(" Check SP1 does not have SP2 lan0, lan1, lan2 any more. ")
        self.CHECK_SP1_HAS_Route()
        self.checkSP2Lan0_NOT_inSP1RouteTable()
        self.checkSP2Lan1_NOT_inSP1RouteTable()        
        self.checkSP2Lan2_NOT_inSP1RouteTable()
        
        
        # Check SP2 still has this route     
        self.step.genStep(" Check SP2 still has the route after disable SP2 auto-subnet. The 2nd check.")
        self.check_SP_has_route()
        
       
        self.ospfc=['system auto-subnet add-local-lan enable']
        self.sp2.config_SP_OSPF(self.ospfc) 




