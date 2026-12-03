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
    pytest.mark.maxRestart600,
    pytest.mark.cindyG,
    pytest.mark.test_ipv4_BGP_GracefulRestart_a10_enable_reboot_master_maxRestart_3600,
    pytest.mark.rebootBoth1
]

class Test_ipv4_BGP_GracefulRestart_a10_enable_reboot_master_maxRestart_3600(TestCase):
    """
    VXOA-: This is 3600
    author: cchao
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.sp_name = ['ECVA', 'ECVB']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            #self.step.genInfo( " *** *** *** ")
            self.step.genInfo ("%s" % self.sps[0])
            self.step.genInfo( " *** *** *** ")
        self.spsessions = [ApplianceSession(x) for x in self.sps] 
        self.sp1=OSPF_SP_lib(self.spsessions[0], self.sps) 
        self.sp2=OSPF_SP_lib(self.spsessions[1], self.sps)
        
        self.gmsrest = GmsRest() 
        
        self.flowHelp = FlowsHelpers()
        
        self.flowthings = Flowlib()   
        
        self.tgs_name = ['tga1', 'tgb1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')           
        
        
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        self.step.genInfo( "self.sp1_lan0 = %s" % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        self.step.genInfo( "self.sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_lan2 = self.tb_params['ecva-lan2-ip']
        self.step.genInfo( "self.sp1_lan2 = %s " % self.sp1_lan2)        
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        self.step.genInfo( "self.sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        self.step.genInfo( "self.sp1_wan1 = %s " % self.sp1_wan1)
        self.sp1_wan2 = self.tb_params['ecva-wan2-ip']
        self.step.genInfo( "self.sp1_wan2 = %s " % self.sp1_wan2)        
        self.lan0, self.lan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])  
        self.lan1, self.lan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])  
        self.lan2, self.lan2_zero=self.sp1.SPNetwork(self.tb_params['ecva-lan2-ip'])        
        self.wan0, self.wan0_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])       
        self.wan1, self.wan1_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.wan2, self.wan2_zero=self.sp1.SPNetwork(self.tb_params['ecva-wan2-ip'])
        self.sprouterid=self.lan0+'.100'
        self.sp1Lan0_with_zero = self.lan0_zero + '/24'
        self.sp1Lan1_with_zero = self.lan1_zero + '/24'
        self.sp1Lan2_with_zero = self.lan2_zero + '/24'
        self.sp1Wan0_with_zero = self.wan0_zero + '/24'
        self.sp1Wan1_with_zero = self.wan1_zero + '/24'
        self.sp1Wan2_with_zero = self.wan2_zero + '/24'

        
        self.sp2_lan0 = self.tb_params['ecvb-lan0-ip']
        self.step.genInfo( "self.sp2_lan0 = %s" % self.sp2_lan0)
        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        self.step.genInfo( "self.sp2_lan1 = %s " % self.sp2_lan1)
        self.sp2_lan2 = self.tb_params['ecvb-lan2-ip']
        self.step.genInfo( "self.sp2_lan2 = %s " % self.sp2_lan2)        
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        self.step.genInfo( "self.sp2_wan0 = %s " % self.sp2_wan0)
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']
        self.step.genInfo( "self.sp2_wan1 = %s " % self.sp2_wan1)
        self.sp2_wan2 = self.tb_params['ecva-wan2-ip']
        self.step.genInfo( "self.sp2_wan2 = %s " % self.sp2_wan2)           
        self.sp2lan0, self.sp2lan0_zero=self.sp2.SPNetwork(self.tb_params['ecvb-lan0-ip'])  
        self.sp2lan1, self.sp2lan1_zero=self.sp2.SPNetwork(self.tb_params['ecvb-lan1-ip']) 
        self.sp2lan2, self.sp2lan2_zero=self.sp2.SPNetwork(self.tb_params['ecvb-lan2-ip'])        
        self.sp2wan0, self.sp2wan0_zero=self.sp1.SPNetwork(self.tb_params['ecvb-wan0-ip'])       
        self.sp2wan1, self.sp2wan1_zero=self.sp1.SPNetwork(self.tb_params['ecvb-wan1-ip'])
        self.sp2wan2, self.sp2wan2_zero=self.sp1.SPNetwork(self.tb_params['ecvb-wan2-ip'])
        self.sp2routerid=self.sp2lan0+'.100'        
        self.sp2Lan0_with_zero = self.sp2lan0_zero + '/24'
        self.sp2Lan1_with_zero = self.sp2lan1_zero + '/24'
        self.sp2Lan2_with_zero = self.sp2lan2_zero + '/24'
        self.sp2Wan0_with_zero = self.sp2wan0_zero + '/24'
        self.sp2Wan1_with_zero = self.sp2wan1_zero + '/24'
        self.sp2Wan2_with_zero = self.sp2wan2_zero + '/24'
        
        
        
        self.wanem1_eth1 = self.tb_params['wanem1-eth1']
        self.step.genInfo( "self.wanem1_eth1= %s " % self.wanem1_eth1) 
        self.wanem1_eth2 = self.tb_params['wanem1-eth2']
        self.step.genInfo( "self.wanem1_eth2= %s " % self.wanem1_eth2)
        self.wanem2_eth1 = self.tb_params['wanem2-eth1']
        self.step.genInfo( "self.wanem2_eth1= %s " % self.wanem2_eth1)
        self.wanem2_eth2 = self.tb_params['wanem2-eth2']
        self.step.genInfo( "self.wanem2_eth2= %s " % self.wanem2_eth2)        
        self.wanem3_eth1 = self.tb_params['wanem3-eth1']
        self.step.genInfo( "self.wanem3_eth1= %s " % self.wanem3_eth1)
        self.wanem3_eth2 = self.tb_params['wanem3-eth2']
        self.step.genInfo( "self.wanem3_eth2= %s " % self.wanem3_eth2)   
        self.wanem2Eth1, self.wanem2Eth1_zero = self.sp1.SPNetwork(self.tb_params['wanem2-eth1'])
        self.wanem2Eth1_with_zero = self.wanem2Eth1_zero + '/24'
       
        
        self.vra1_g2 = self.tb_params['VR1-g2']
        self.step.genInfo( "self.vra1_g2 = %s " % self.vra1_g2)
        self.vra1_g3 = self.tb_params['VR1-g3']
        self.step.genInfo( "self.vra1_g3 = %s " % self.vra1_g3)  
        self.vra1g2, self.vra1g2_zero=self.sp1.SPNetwork(self.tb_params['VR1-g2'])
        self.vra1g2_with_zero = self.vra1g2_zero + '/24'
        self.vra1g3, self.vra1g3_zero=self.sp1.SPNetwork(self.tb_params['VR1-g3'])
        self.vra1g3_with_zero = self.vra1g3_zero + '/24'
        self.step.genInfo("self.vra1g2: %s, self.vra1g2_zero: %s, self.vra1g2_with_zero: %s" % (self.vra1g2, self.vra1g2_zero, self.vra1g2_with_zero))
        self.step.genInfo("self.vra1g3: %s, self.vra1g3_zero: %s, self.vra1g3_with_zero: %s" % (self.vra1g3, self.vra1g3_zero, self.vra1g3_with_zero))
        self.vra1routerid = self.vra1g2 + '.100'
        
        
        self.vra2_g2 = self.tb_params['VR2-g2']
        self.step.genInfo( "self.vra2_g2 = %s " % self.vra2_g2)  
        self.vra2_g3 = self.tb_params['VR2-g3']
        self.step.genInfo( "self.vra2_g3 = %s " % self.vra2_g3)  
        self.vra2g2, self.vra2g2_zero=self.sp1.SPNetwork(self.tb_params['VR2-g2'])
        self.vra2g2_with_zero = self.vra2g2_zero + '/24'
        self.vra2g3, self.vra2g3_zero=self.sp1.SPNetwork(self.tb_params['VR2-g3'])
        self.vra2g3_with_zero = self.vra2g3_zero + '/24'
        self.step.genInfo("self.vra2g2: %s, self.vra2g2_zero: %s, self.vra2g2_with_zero: %s" % (self.vra2g2, self.vra2g2_zero, self.vra2g2_with_zero))
        self.step.genInfo("self.vra2g3: %s, self.vra2g3_zero: %s, self.vra2g3_with_zero: %s" % (self.vra2g3, self.vra2g3_zero, self.vra2g3_with_zero))
        self.vra2routerid = self.vra2g2 + '.100'


        self.vra3_g2 = self.tb_params['VR3-g2']
        self.step.genInfo( "self.vra3_g2 = %s " % self.vra3_g2)   
        self.vra3_g3 = self.tb_params['VR3-g3']
        self.step.genInfo( "self.vra3_g3 = %s " % self.vra3_g3) 
        self.vra3g2, self.vra3g2_zero=self.sp1.SPNetwork(self.tb_params['VR3-g2'])
        self.vra3g2_with_zero = self.vra3g2_zero + '/24'
        self.vra3g3, self.vra3g3_zero=self.sp1.SPNetwork(self.tb_params['VR3-g3'])
        self.vra3g3_with_zero = self.vra3g3_zero + '/24'
        self.step.genInfo("self.vra3g2: %s, self.vra3g2_zero: %s, self.vra3g2_with_zero: %s" % (self.vra3g2, self.vra3g2_zero, self.vra3g2_with_zero))
        self.step.genInfo("self.vra3g3: %s, self.vra3g3_zero: %s, self.vra3g3_with_zero: %s" % (self.vra3g3, self.vra3g3_zero, self.vra3g3_with_zero))        
        self.vra3routerid = self.vra3g2 + '.100'
        
                        
        self.vra4_g2 = self.tb_params['VR4-g2']
        self.step.genInfo( "self.vra4_g2 = %s " % self.vra4_g2)   
        self.vra4_g3 = self.tb_params['VR4-g3']
        self.step.genInfo( "self.vra4_g3 = %s " % self.vra4_g3)         
        self.vra4g2, self.vra4g2_zero=self.sp1.SPNetwork(self.tb_params['VR4-g2'])
        self.vra4g2_with_zero = self.vra4g2_zero + '/24'
        self.vra4g3, self.vra4g3_zero=self.sp1.SPNetwork(self.tb_params['VR4-g3'])
        self.vra4g3_with_zero = self.vra4g3_zero + '/24'   
        self.step.genInfo("self.vra4g2: %s, self.vra4g2_zero: %s, self.vra4g2_with_zero: %s" % (self.vra4g2, self.vra4g2_zero, self.vra4g2_with_zero))
        self.step.genInfo("self.vra4g3: %s, self.vra4g3_zero: %s, self.vra4g3_with_zero: %s" % (self.vra4g3, self.vra4g3_zero, self.vra4g3_with_zero))  
        self.vra4routerid = self.vra4g2 + '.100'


        self.vra5_g2 = self.tb_params['VR5-g2']
        self.step.genInfo( "self.vra5_g2 = %s " % self.vra5_g2)   
        self.vra5_g3 = self.tb_params['VR5-g3']
        self.step.genInfo( "self.vra5_g3 = %s " % self.vra5_g3)         
        self.vra5g2, self.vra5g2_zero=self.sp1.SPNetwork(self.tb_params['VR5-g2'])
        self.vra5g2_with_zero = self.vra5g2_zero + '/24'
        self.vra5g3, self.vra5g3_zero=self.sp1.SPNetwork(self.tb_params['VR5-g3'])
        self.vra5g3_with_zero = self.vra5g3_zero + '/24'   
        self.step.genInfo("self.vra5g2: %s, self.vra5g2_zero: %s, self.vra5g2_with_zero: %s" % (self.vra5g2, self.vra5g2_zero, self.vra5g2_with_zero))
        self.step.genInfo("self.vra5g3: %s, self.vra5g3_zero: %s, self.vra5g3_with_zero: %s" % (self.vra5g3, self.vra5g3_zero, self.vra5g3_with_zero))  
        self.vra5routerid = self.vra5g2 + '.100'        


        self.vra6_g2 = self.tb_params['VR6-g2']
        self.step.genInfo( "self.vra6_g2 = %s " % self.vra6_g2)   
        self.vra6_g3 = self.tb_params['VR6-g3']
        self.step.genInfo( "self.vra6_g3 = %s " % self.vra6_g3)         
        self.vra6g2, self.vra6g2_zero=self.sp1.SPNetwork(self.tb_params['VR6-g2'])
        self.vra6g2_with_zero = self.vra6g2_zero + '/24'
        self.vra6g3, self.vra6g3_zero=self.sp1.SPNetwork(self.tb_params['VR6-g3'])
        self.vra6g3_with_zero = self.vra6g3_zero + '/24'   
        self.step.genInfo("self.vra6g2: %s, self.vra6g2_zero: %s, self.vra6g2_with_zero: %s" % (self.vra6g2, self.vra6g2_zero, self.vra6g2_with_zero))
        self.step.genInfo("self.vra6g3: %s, self.vra6g3_zero: %s, self.vra6g3_with_zero: %s" % (self.vra6g3, self.vra6g3_zero, self.vra6g3_with_zero))  
        self.vra6routerid = self.vra6g2 + '.100'

        
        self.vra7_g2 = self.tb_params['VR7-g2']
        self.step.genInfo( "self.vra7_g2 = %s " % self.vra7_g2)   
        self.vra7_g3 = self.tb_params['VR7-g3']
        self.step.genInfo( "self.vra7_g3 = %s " % self.vra7_g3)   
        self.vra7_g4 = self.tb_params['VR7-g4']
        self.step.genInfo( "self.vra7_g4 = %s " % self.vra7_g4)          
        self.vra7g2, self.vra7g2_zero=self.sp1.SPNetwork(self.tb_params['VR7-g2'])
        self.vra7g2_with_zero = self.vra7g2_zero + '/24'
        self.vra7g3, self.vra7g3_zero=self.sp1.SPNetwork(self.tb_params['VR7-g3'])
        self.vra7g3_with_zero = self.vra7g3_zero + '/24'   
        self.step.genInfo("self.vra7g2: %s, self.vra7g2_zero: %s, self.vra7g2_with_zero: %s" % (self.vra7g2, self.vra7g2_zero, self.vra7g2_with_zero))
        self.step.genInfo("self.vra7g3: %s, self.vra7g3_zero: %s, self.vra7g3_with_zero: %s" % (self.vra7g3, self.vra7g3_zero, self.vra7g3_with_zero))         
        self.vra7routerid = self.vra7g2 + '.100'
        
        
        self.vra8_g2 = self.tb_params['VR8-g2']
        self.step.genInfo( "self.vra8_g2 = %s " % self.vra8_g2)   
        self.vra8_g3 = self.tb_params['VR8-g3']
        self.step.genInfo( "self.vra8_g3 = %s " % self.vra8_g3)   
        self.vra8_g4 = self.tb_params['VR8-g4']
        self.step.genInfo( "self.vra8_g4 = %s " % self.vra8_g4)          
        self.vra8g2, self.vra8g2_zero=self.sp1.SPNetwork(self.tb_params['VR8-g2'])
        self.vra8g2_with_zero = self.vra8g2_zero + '/24'
        self.vra8g3, self.vra8g3_zero=self.sp1.SPNetwork(self.tb_params['VR8-g3'])
        self.vra8g3_with_zero = self.vra8g3_zero + '/24'   
        self.step.genInfo("self.vra8g2: %s, self.vra8g2_zero: %s, self.vra8g2_with_zero: %s" % (self.vra8g2, self.vra8g2_zero, self.vra8g2_with_zero))
        self.step.genInfo("self.vra8g3: %s, self.vra8g3_zero: %s, self.vra8g3_with_zero: %s" % (self.vra8g3, self.vra8g3_zero, self.vra8g3_with_zero))         
        self.vra8routerid = self.vra8g2 + '.100'
        
        
        self.vrb9_g2 = self.tb_params['VR9-g2']
        self.step.genInfo( "self.vrb9_g2 = %s " % self.vrb9_g2)   
        self.vrb9_g3 = self.tb_params['VR9-g3']
        self.step.genInfo( "self.vrb9_g3 = %s " % self.vrb9_g3)         
        self.vrb9g2, self.vrb9g2_zero=self.sp1.SPNetwork(self.tb_params['VR9-g2'])
        self.vrb9g2_with_zero = self.vrb9g2_zero + '/24'
        self.vrb9g3, self.vrb9g3_zero=self.sp1.SPNetwork(self.tb_params['VR9-g3'])
        self.vrb9g3_with_zero = self.vrb9g3_zero + '/24'   
        self.step.genInfo("self.vrb9g2: %s, self.vrb9g2_zero: %s, self.vrb9g2_with_zero: %s" % (self.vrb9g2, self.vrb9g2_zero, self.vrb9g2_with_zero))
        self.step.genInfo("self.vrb9g3: %s, self.vrb9g3_zero: %s, self.vrb9g3_with_zero: %s" % (self.vrb9g3, self.vrb9g3_zero, self.vrb9g3_with_zero))  
        self.vrb9routerid = self.vrb9g2 + '.100'
        
        
        self.vrb10_g2 = self.tb_params['VR10-g2']
        self.step.genInfo( "self.vrb10_g2 = %s " % self.vrb10_g2)   
        self.vrb10_g3 = self.tb_params['VR10-g3']
        self.step.genInfo( "self.vrb10_g3 = %s " % self.vrb10_g3)         
        self.vrb10g2, self.vrb10g2_zero=self.sp1.SPNetwork(self.tb_params['VR10-g2'])
        self.vrb10g2_with_zero = self.vrb10g2_zero + '/24'
        self.vrb10g3, self.vrb10g3_zero=self.sp1.SPNetwork(self.tb_params['VR10-g3'])
        self.vrb10g3_with_zero = self.vrb10g3_zero + '/24'   
        self.step.genInfo("self.vrb10g2: %s, self.vrb10g2_zero: %s, self.vrb10g2_with_zero: %s" % (self.vrb10g2, self.vrb10g2_zero, self.vrb10g2_with_zero))
        self.step.genInfo("self.vrb10g3: %s, self.vrb10g3_zero: %s, self.vrb10g3_with_zero: %s" % (self.vrb10g3, self.vrb10g3_zero, self.vrb10g3_with_zero))  
        self.vrb10routerid = self.vrb10g2 + '.100'        
        
        
        self.vrb11_g2 = self.tb_params['VR11-g2']
        self.step.genInfo( "self.vrb11_g2 = %s " % self.vrb11_g2)   
        self.vrb11_g3 = self.tb_params['VR11-g3']
        self.step.genInfo( "self.vrb11_g3 = %s " % self.vrb11_g3)         
        self.vrb11g2, self.vrb11g2_zero=self.sp1.SPNetwork(self.tb_params['VR11-g2'])
        self.vrb11g2_with_zero = self.vrb11g2_zero + '/24'
        self.vrb11g3, self.vrb11g3_zero=self.sp1.SPNetwork(self.tb_params['VR11-g3'])
        self.vrb11g3_with_zero = self.vrb11g3_zero + '/24'   
        self.step.genInfo("self.vrb11g2: %s, self.vrb11g2_zero: %s, self.vrb11g2_with_zero: %s" % (self.vrb11g2, self.vrb11g2_zero, self.vrb11g2_with_zero))
        self.step.genInfo("self.vrb11g3: %s, self.vrb11g3_zero: %s, self.vrb11g3_with_zero: %s" % (self.vrb11g3, self.vrb11g3_zero, self.vrb11g3_with_zero))          
        self.vrb11routerid = self.vrb11g2 + '.100'
        
        
        self.vrb12_g2 = self.tb_params['VR12-g2']
        self.step.genInfo( "self.vrb12_g2 = %s " % self.vrb12_g2)   
        self.vrb12_g3 = self.tb_params['VR12-g3']
        self.step.genInfo( "self.vrb12_g3 = %s " % self.vrb12_g3)         
        self.vrb12g2, self.vrb12g2_zero=self.sp1.SPNetwork(self.tb_params['VR12-g2'])
        self.vrb12g2_with_zero = self.vrb12g2_zero + '/24'
        self.vrb12g3, self.vrb12g3_zero=self.sp1.SPNetwork(self.tb_params['VR12-g3'])
        self.vrb12g3_with_zero = self.vrb12g3_zero + '/24'   
        self.step.genInfo("self.vrb12g2: %s, self.vrb12g2_zero: %s, self.vrb12g2_with_zero: %s" % (self.vrb12g2, self.vrb12g2_zero, self.vrb12g2_with_zero))
        self.step.genInfo("self.vrb12g3: %s, self.vrb12g3_zero: %s, self.vrb12g3_with_zero: %s" % (self.vrb12g3, self.vrb12g3_zero, self.vrb12g3_with_zero))         
        self.vrb12routerid = self.vrb12g2 + '.100'
        
        
        self.vrb13_g2 = self.tb_params['VR13-g2']
        self.step.genInfo( "self.vrb13_g2 = %s " % self.vrb13_g2)   
        self.vrb13_g3 = self.tb_params['VR13-g3']
        self.step.genInfo( "self.vrb13_g3 = %s " % self.vrb13_g3)         
        self.vrb13g2, self.vrb13g2_zero=self.sp1.SPNetwork(self.tb_params['VR13-g2'])
        self.vrb13g2_with_zero = self.vrb13g2_zero + '/24'
        self.vrb13g3, self.vrb13g3_zero=self.sp1.SPNetwork(self.tb_params['VR13-g3'])
        self.vrb13g3_with_zero = self.vrb13g3_zero + '/24'   
        self.step.genInfo("self.vrb13g2: %s, self.vrb13g2_zero: %s, self.vrb13g2_with_zero: %s" % (self.vrb13g2, self.vrb13g2_zero, self.vrb13g2_with_zero))
        self.step.genInfo("self.vrb13g3: %s, self.vrb13g3_zero: %s, self.vrb13g3_with_zero: %s" % (self.vrb13g3, self.vrb13g3_zero, self.vrb13g3_with_zero))         
        self.vrb13routerid = self.vrb13g2 + '.100'
        
        
        self.vrb14_g2 = self.tb_params['VR14-g2']
        self.step.genInfo( "self.vrb14_g2 = %s " % self.vrb14_g2)   
        self.vrb14_g3 = self.tb_params['VR14-g3']
        self.step.genInfo( "self.vrb14_g3 = %s " % self.vrb14_g3)         
        self.vrb14g2, self.vrb14g2_zero=self.sp1.SPNetwork(self.tb_params['VR14-g2'])
        self.vrb14g2_with_zero = self.vrb14g2_zero + '/24'
        self.vrb14g3, self.vrb14g3_zero=self.sp1.SPNetwork(self.tb_params['VR14-g3'])
        self.vrb14g3_with_zero = self.vrb14g3_zero + '/24'   
        self.step.genInfo("self.vrb14g2: %s, self.vrb14g2_zero: %s, self.vrb14g2_with_zero: %s" % (self.vrb14g2, self.vrb14g2_zero, self.vrb14g2_with_zero))
        self.step.genInfo("self.vrb14g3: %s, self.vrb14g3_zero: %s, self.vrb14g3_with_zero: %s" % (self.vrb14g3, self.vrb14g3_zero, self.vrb14g3_with_zero))         
        self.vrb14routerid = self.vrb14g2 + '.100'
        
        
        
        self.vrb15_g2 = self.tb_params['VR15-g2']
        self.step.genInfo( "self.vrb15_g2 = %s " % self.vrb15_g2)   
        self.vrb15_g3 = self.tb_params['VR15-g3']
        self.step.genInfo( "self.vrb15_g3 = %s " % self.vrb15_g3)         
        self.vrb15g2, self.vrb15g2_zero=self.sp1.SPNetwork(self.tb_params['VR15-g2'])
        self.vrb15g2_with_zero = self.vrb15g2_zero + '/24'
        self.vrb15g3, self.vrb15g3_zero=self.sp1.SPNetwork(self.tb_params['VR15-g3'])
        self.vrb15g3_with_zero = self.vrb15g3_zero + '/24'   
        self.step.genInfo("self.vrb15g2: %s, self.vrb15g2_zero: %s, self.vrb15g2_with_zero: %s" % (self.vrb15g2, self.vrb15g2_zero, self.vrb15g2_with_zero))
        self.step.genInfo("self.vrb13g3: %s, self.vrb13g3_zero: %s, self.vrb13g3_with_zero: %s" % (self.vrb15g3, self.vrb15g3_zero, self.vrb15g3_with_zero))   
        self.vrb15routerid = self.vrb15g2 + '.100'


        self.vrc16_g2 = self.tb_params['VR16-g2']
        self.step.genInfo( "self.vrc16_g2 = %s " % self.vrc16_g2)   
        self.vrc16_g3 = self.tb_params['VR16-g3']
        self.step.genInfo( "self.vrc16_g3 = %s " % self.vrc16_g3)         
        self.vrc16g2, self.vrc16g2_zero=self.sp1.SPNetwork(self.tb_params['VR16-g2'])
        self.vrc16g2_with_zero = self.vrc16g2_zero + '/24'
        self.vrc16g3, self.vrc16g3_zero=self.sp1.SPNetwork(self.tb_params['VR16-g3'])
        self.vrc16g3_with_zero = self.vrc16g3_zero + '/24'   
        self.step.genInfo("self.vrc16g2: %s, self.vrc16g2_zero: %s, self.vrc16g2_with_zero: %s" % (self.vrc16g2, self.vrc16g2_zero, self.vrc16g2_with_zero))
        self.step.genInfo("self.vrc16g3: %s, self.vrc16g3_zero: %s, self.vrc16g3_with_zero: %s" % (self.vrc16g3, self.vrc16g3_zero, self.vrc16g3_with_zero))   
        self.vrc16routerid = self.vrc16g2 + '.100'


        self.tga1_eth1 = self.tb_params['tga1-eth1']
        self.step.genInfo( "self.tga1_eth1 = %s " % self.tga1_eth1 )
        self.tga1Eth1, self.tga1_eth1_zero = self.sp1.SPNetwork(self.tga1_eth1)
        self.tga1Eth1_with_zero =  self.tga1_eth1_zero + '/24'  
        self.step.genInfo("self.tga1Eth1: %s, self.tga1_eth1_zero: %s, self.tga1Eth1_with_zero: %s" % (self.tga1Eth1, self.tga1_eth1_zero, self.tga1Eth1_with_zero))        
                
        self.tga2_eth1 = self.tb_params['tga2-eth1']
        self.step.genInfo( "self.tga2_eth1 = %s " % self.tga2_eth1 )
        self.tga2Eth1, self.tga2_eth1_zero = self.sp1.SPNetwork(self.tga2_eth1)
        self.tga2Eth1_with_zero =  self.tga2_eth1_zero + '/24'  
        self.step.genInfo("self.tga2Eth1: %s, self.tga2_eth1_zero: %s, self.tga2Eth1_with_zero: %s" % (self.tga2Eth1, self.tga2_eth1_zero, self.tga2Eth1_with_zero))        

        
        self.tga3_eth1 = self.tb_params['tga3-eth1']
        self.step.genInfo( "self.tga3_eth1 = %s " % self.tga3_eth1 ) 
        self.tga3Eth1, self.tga3_eth1_zero = self.sp1.SPNetwork(self.tga3_eth1)
        self.tga3Eth1_with_zero =  self.tga3_eth1_zero + '/24'  
        self.step.genInfo("self.tga3Eth1: %s, self.tga3_eth1_zero: %s, self.tga3Eth1_with_zero: %s" % (self.tga3Eth1, self.tga3_eth1_zero, self.tga3Eth1_with_zero))     

        
        self.tga4_eth1 = self.tb_params['tga4-eth1']
        self.step.genInfo( "self.tga4_eth1 = %s " % self.tga4_eth1 )
        self.tga4Eth1, self.tga4_eth1_zero = self.sp1.SPNetwork(self.tga4_eth1)
        self.tga4Eth1_with_zero =  self.tga4_eth1_zero + '/24'  
        self.step.genInfo("self.tga4Eth1: %s, self.tga4_eth1_zero: %s, self.tga4Eth1_with_zero: %s" % (self.tga4Eth1, self.tga4_eth1_zero, self.tga4Eth1_with_zero))        
        
                
        self.tga5_eth1 = self.tb_params['tga5-eth1']
        self.step.genInfo( "self.tga5_eth1 = %s " % self.tga5_eth1 )
        self.tga5Eth1, self.tga5_eth1_zero = self.sp1.SPNetwork(self.tga5_eth1)
        self.tga5Eth1_with_zero =  self.tga5_eth1_zero + '/24'  
        self.step.genInfo("self.tga5Eth1: %s, self.tga5_eth1_zero: %s, self.tga5Eth1_with_zero: %s" % (self.tga5Eth1, self.tga5_eth1_zero, self.tga5Eth1_with_zero))



        self.tgb1_eth1 = self.tb_params['tgb1-eth1']
        self.step.genInfo( "self.tgb1_eth1 = %s " % self.tgb1_eth1 )
        self.tgb1Eth1, self.tgb1_eth1_zero = self.sp1.SPNetwork(self.tgb1_eth1)
        self.tgb1Eth1_with_zero =  self.tgb1_eth1_zero + '/24'  
        self.step.genInfo("self.tgb1Eth1: %s, self.tgb1_eth1_zero: %s, self.tgb1Eth1_with_zero: %s" % (self.tgb1Eth1, self.tgb1_eth1_zero, self.tgb1Eth1_with_zero))        
                
        self.tgb2_eth1 = self.tb_params['tgb2-eth1']
        self.step.genInfo( "self.tgb2_eth1 = %s " % self.tgb2_eth1 )
        self.tgb2Eth1, self.tgb2_eth1_zero = self.sp1.SPNetwork(self.tgb2_eth1)
        self.tgb2Eth1_with_zero =  self.tgb2_eth1_zero + '/24'  
        self.step.genInfo("self.tgb2Eth1: %s, self.tgb2_eth1_zero: %s, self.tgb2Eth1_with_zero: %s" % (self.tgb2Eth1, self.tgb2_eth1_zero, self.tgb2Eth1_with_zero))        

        
        self.tgb3_eth1 = self.tb_params['tgb3-eth1']
        self.step.genInfo( "self.tgb3_eth1 = %s " % self.tgb3_eth1 ) 
        self.tgb3Eth1, self.tgb3_eth1_zero = self.sp1.SPNetwork(self.tgb3_eth1)
        self.tgb3Eth1_with_zero =  self.tgb3_eth1_zero + '/24'  
        self.step.genInfo("self.tgb3Eth1: %s, self.tgb3_eth1_zero: %s, self.tgb3Eth1_with_zero: %s" % (self.tgb3Eth1, self.tgb3_eth1_zero, self.tgb3Eth1_with_zero))     


        self.tgc1_eth1 = self.tb_params['tgc1-eth1']
        self.step.genInfo( "self.tgc1_eth1 = %s " % self.tgc1_eth1 )
        self.tgc1Eth1, self.tgc1_eth1_zero = self.sp1.SPNetwork(self.tgc1_eth1)
        self.tgc1Eth1_with_zero =  self.tgc1_eth1_zero + '/24'  
        self.step.genInfo("self.tgc1Eth1: %s, self.tgc1_eth1_zero: %s, self.tgc1Eth1_with_zero: %s" % (self.tgc1Eth1, self.tgc1_eth1_zero, self.tgc1Eth1_with_zero))
        
        
        #self.vr_names = ["VR1", "VR2", "VR3", "VR4", "VR5", "VR8", "VR9", "VR13", "VR14", "VR15"]
        self.vr_names = ["VR10", "VR11", "VR15"]
        if len(self.vr_names) >0:
            self.vrs = createSpecificVRInfo(self.vr_names)     


        self.spip1 = self.sps[0]["mgmt_addr"]            
        self.spip2 = self.sps[1]["mgmt_addr"] 
        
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

        self.beyond821 = compareApplianceVersion(self.spsessions[0], "8.2.1")

        
    def test_ipv4_BGP_GracefulRestart_a10_enable_reboot_master_maxRestart_3600(self): 
        d1 = d2 = d3 = d4 = d5 = 0
        rd1 = rd2 = rd3 = rd4 =rd5 = 0        

        #Enable BGP Graceful Restart in ECVB
        #self.step.genStep(" Default value for max-restart-time to 120 and stale-path-time to 150. ")
        #self.ospfc=['bgp graceful-restart enable', 'bgp graceful-restart stale-path-time 150', 'bgp graceful-restart max-restart-time 120']
        #self.sp2.config_SP_OSPF(self.ospfc)
        #self.sp2.Check_BGP_GracefulRestart_status('Yes')
        
        #self.__cleanup_overlay()
        #self.__configVRRP_cisco_Routers()
        #self.__original_AD_values()                
        #self.__buildoverlay()

        self.sp2newhandle = self.RebootSP2()
        self.sp2=OSPF_SP_lib(self.sp2newhandle,self.sps)

        
        self.__ConfigEBGP_appliance_crouter_and_verify_establish()
        self.__crouter_redistribute_to_SP()
        self.__enable_BGP_GracefulRestart_Appliance()
        self.check_SP_has_route()
        
        self.step.genInfo("Config eBGP peer in SP2 and verify the eBGP peer is established.")
        if self.beyond821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp asn 100',
                          'bgp neighbor %s remote-as 1000' % self.crouter_vrrp_ip,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.crouter_vrrp_ip,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.crouter_vrrp_ip,
                          'bgp enable']
        else:
            self.ospfc=['bgp disable', 'ospf disable', 'bgp asn 100', 'bgp neighbor %s remote-as 1000 branch' % self.crouter_vrrp_ip, 'bgp enable']
        self.sp2.config_SP_OSPF(self.ospfc)   
        self.step.genStep("Verify SP2, VRB10 eBGP is established ")     
        bgpup=self.sp2.ChkBGPState(self.crouter_vrrp_ip)
        if bgpup == 1:
            self.step.genInfo(' == SP2 ebgp with VRB10 is UP.')
        else:
            self.step.genInfo('== SP2 ebgp with VRB10 is NOT up. ==')
        
        
        
        
        self.step.genStep(" UI to change max-restart-time to 3600 and stale-path-time to 3600. ")
        subnet_data = {
            "graceful_restart_en": 'true',
            "asn": 100,
            "enable": 'true',
            "max_restart_time": 3600,
            "stale_path_time": 3600,
            "rtr_id": (lab_credentials.get('ip_1393'))
        }        
        
        val2 = appliancePost(RestURL.BGP_CONFIG, subnet_data, other_app='yes')
        self.step.genInfo(val2)
        
        self.step.genStep(" Check max_restart_time is 3600. ")
        val1 = self.flowthings.BGP_configPage_by_SP(RestURL.BGP_CONFIG, self.sps[1], self.spip2)
        self.step.genInfo(json.dumps(val1, indent=4))
      
        if val1["max_restart_time"] == 3600:
            self.step.genInfo(" The new max_restart_time %s is set correctly by REST api" % val1["max_restart_time"])
        else:
            raise AssertionError(" The new max_restart_time %s is not set correctly by REST api" % val1["max_restart_time"])    
        
            
        self.step.genStep(" Change VR10 max_restart_time to 3600, stale_path_time to 3600." )
        #r1 = self.vrs[0]['vr_sess'].execute("show version")
        #self.step.genInfo(r1)
        
        vrcli = ["config t", "router bgp 1000", "bgp graceful-restart restart-time 3600", "bgp graceful-restart stalepath-time 3600", "exit", "exit"]
        for x in vrcli:
            r10 = self.vrs[0]['vr_sess'].execute(x, timeout=120)
            self.step.genInfo(r10)
            
        

        self.step.genStep(" Change VR11 max_restart_time to 3600, stale_path_time to 3600." )
        vrcliVR11 = ["config t", "router bgp 1000", "bgp graceful-restart restart-time 3600", "bgp graceful-restart stalepath-time 3600", "exit", "exit"]
        for x in vrcliVR11:
            r11 = self.vrs[1]['vr_sess'].execute(x, timeout=120)
            self.step.genInfo(r11)

            
        self.step.genStep(" Reset BGP to re-established because Graceful Restart value change . ")        
        self.Reset_BGP()
        self.sp2.Check_BGP_GracefulRestart_status('Yes')            
            
            
            
        # Check SP2 have the bgp route.         
        self.check_SP_has_route()                
        

        
       
        
        # reboot VR10. 
        self.step.genStep(" Reboot VR10 the vrrp master and reboot VR11. ")
        self.Reboot_VR_master()
        self.Reboot_VR_backup()   
        self.step.genInfo(" Wait 30 seconds for VR10 and VR11 to real reboot. ")
        time.sleep(30)            
        
        self.step.genStep(" Start counting max_restart_time ....... ")
        startT = time.time()
        endTsp1 = endT = 0

        
        z=0
        error_flag=0
        while z < 1850:
            time.sleep(2)
            flag2 = self.sp2.Show_Subnet_Dump(self.crouterVRRPtoTG_with_zero, countPerSec=True)
            self.step.genInfo(flag2)
            if flag2 == 0:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)
                error_flag += 1
                if error_flag == 2:
                    self.step.genStep(" Stop counting max_restart_time for SP2 ....... ")
                    self.step.genStep(" Value of Z: %s " % z)
                    endT = time.time()
                    z = 9000
            else:
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)      
                self.step.genInfo('Z Value: %s' % z)
                z = z+1
                    
                            
     
        if endT != 0:    
            howlongsp2 = endT - startT
            self.step.genInfo(" Elapse time of SP2 remove the route: %s" % howlongsp2)
            raise AssertionError(" Route should not be removed less than 3600 seconds in SP2. ")
        else:
            self.step.genInfo(" SP2  keeps this route longer than 3600 seconds, do not know exactlly how long. ")
                        
        
 
    def tearDown(self):
        #self.__check_pings
        #self.__cleanup_Overlay
        #self.ospfc=['no system router rtr4 ip %s label' % self.sp2_wan0]
        #self.sp2.config_SP_OSPF(self.ospfc)
        #self.ospfc=['no system router rtr4 ip %s label' % self.sp1_wan0]
        #self.sp1.config_SP_OSPF(self.ospfc)
        #self.ospfc=['no system router rtr5 ip %s label' % self.sp1_wan1]
        #self.sp1.config_SP_OSPF(self.ospfc)
        self.sp2handle3 = self.RebootSP2()
        
               
        #self.ospfc=['no bgp graceful-restart enable', 'no bgp asn 1000', 'no bgp neighbor %s ' % self.crouter_vrrp_ip, 'bgp disable']
        #self.sp2.config_SP_OSPF(self.ospfc)
        
        #clearAllVRInfo(self.vrs)
        #self.spsessions[0].close()
        self.sp2handle3.close()    


    def __original_AD_values(self):
        self.ospfc=['system admin-distance subnet-shared 10' ]
        self.sp1.config_SP_OSPF(self.ospfc)        
        self.ospfc=['system admin-distance ebgp 25' ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance ibgp 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance local 1']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance ospf 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance remote-bgp 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance remote-ospf 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['system auto-subnet bgp-redistribute disable', 'system auto-subnet ospf-redistribute disable', 'no ospf redistribute bgp', 'no bgp redistribute ospf' ]
        self.sp1.config_SP_OSPF(self.ospfc)  

        self.ospfc=['system admin-distance subnet-shared 10' ]
        self.sp2.config_SP_OSPF(self.ospfc)        
        self.ospfc=['system admin-distance ebgp 25' ]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance ibgp 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance local 1']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance ospf 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance remote-bgp 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['system admin-distance remote-ospf 20']
        self.sp2.config_SP_OSPF(self.ospfc)                
        self.ospfc1=['system auto-subnet bgp-redistribute disable', 'system auto-subnet ospf-redistribute disable', 'no ospf redistribute bgp', 'no bgp redistribute ospf' ]
        self.sp2.config_SP_OSPF(self.ospfc1)


    def __configVRRP_cisco_Routers(self):
        self.vrs[0]['vr_sess'].execute("enable", timeout=180)
        self.vrs[0]['vr_sess'].execute("terminal length 0", timeout=180)
        self.vrs[0]['vr_sess'].execute("config t", timeout=180)
        self.vrs[0]['vr_sess'].execute("interface gig 2", timeout=180)
        self.vrs[0]['vr_sess'].execute("vrrp 10 ip %s " % self.crouter_vrrp_ip, timeout=180)
        self.vrs[0]['vr_sess'].execute("vrrp 10 priority 110", timeout=180)
        self.vrs[0]['vr_sess'].execute("exit", timeout=180)
        self.vrs[0]['vr_sess'].execute("interface gig 3", timeout=180)
        self.vrs[0]['vr_sess'].execute("vrrp 10 ip %s " % self.crouter_vrrp_ip_to_tg, timeout=180)
        self.vrs[0]['vr_sess'].execute("vrrp 10 priority 110", timeout=180)        
        self.vrs[0]['vr_sess'].execute("exit", timeout=180)
        self.vrs[0]['vr_sess'].execute("exit", timeout=180)

        self.vrs[1]['vr_sess'].execute("enable", timeout=180)
        self.vrs[1]['vr_sess'].execute("terminal length 0", timeout=180)
        self.vrs[1]['vr_sess'].execute("config t", timeout=180)  
        self.vrs[1]['vr_sess'].execute("interface gig 2", timeout=180)
        self.vrs[1]['vr_sess'].execute("vrrp 10 ip %s " % self.crouter_vrrp_ip, timeout=180)
        self.vrs[1]['vr_sess'].execute("exit", timeout=180)
        self.vrs[1]['vr_sess'].execute("interface gig 3", timeout=180)
        self.vrs[1]['vr_sess'].execute("vrrp 10 ip %s " % self.crouter_vrrp_ip_to_tg, timeout=180)
        self.vrs[1]['vr_sess'].execute("exit", timeout=180)
        self.vrs[1]['vr_sess'].execute("exit", timeout=180)
            
    def __ConfigEBGP_appliance_crouter_and_verify_establish(self):
        self.step.genStep(" Config eBGP peer in SP2 lan0 and VR10 and VR11. " )         
        self.step.genStep("Config VR10 eBGP")
        
        self.vrs[0]['vr_sess'].execute("enable", timeout=180)
        self.vrs[0]['vr_sess'].execute("terminal length 0", timeout=180)
        
        out1=self.vrs[0]['vr_sess'].execute("show run", timeout=180) 
        self.vrs[0]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)            
            self.vrs[0]['vr_sess'].execute(v1, timeout=180)
        m2 = re.search(r'router ospf \d+', out1)
        if m2 != None:
            self.step.genInfo("Match OSPF")
            self.step.genInfo(m2.group())
            v2 = 'no ' + m2.group()
            self.step.genInfo(v2)
            self.vrs[0]['vr_sess'].execute(v2, timeout=180)  
        
        vrc1=['config t', 'no router ospf 1', 'router bgp 1000', 'router-id %s' % self.vrb10routerid, 'neighbor %s remote-as 100' % self.sp2_lan0, 'neighbor %s soft-reconfiguration inbound' % self.sp2_lan0, \
        'neighbor %s ha-mode graceful-restart' % self.sp2_lan0, 'bgp graceful-restart restart-time 300', 'bgp graceful-restart stalepath-time 360', 'exit', 'exit']
        for x in vrc1:
            o1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)  
            #self.step.genInfo(o1)
            
        lst1 = ['copy running-config startup-config', '\r']
        for x in lst1:
            o1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(o1)
        
                      
        
        self.step.genStep("Config VR11 eBGP")
        self.vrs[1]['vr_sess'].execute("enable", timeout=180)
        self.vrs[1]['vr_sess'].execute("terminal length 0", timeout=180)
        out1=self.vrs[1]['vr_sess'].execute("show run", timeout=180) 
        self.vrs[1]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)            
            self.vrs[1]['vr_sess'].execute(v1, timeout=180)
        m2 = re.search(r'router ospf \d+', out1)
        if m2 != None:
            self.step.genInfo("Match OSPF")
            self.step.genInfo(m2.group())
            v2 = 'no ' + m2.group()
            self.step.genInfo(v2)
            self.vrs[1]['vr_sess'].execute(v2, timeout=180)  
        
        vrc1=['config t', 'no router ospf 1', 'router bgp 1000', 'router-id %s' % self.vrb11routerid, 'neighbor %s remote-as 100' % self.sp2_lan0, 'neighbor %s soft-reconfiguration inbound' % self.sp2_lan0, \
        'neighbor %s ha-mode graceful-restart' % self.sp2_lan0, 'bgp graceful-restart restart-time 300', 'bgp graceful-restart stalepath-time 360', 'exit', 'exit']
        for x in vrc1:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)          

        lst2 = ['copy running-config startup-config', '\r']
        for x in lst2:
            o2 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(o2)
           
        self.step.genStep("Config ECVB, only master cisco router bgp is established, the other one is idle; however, when master down and up, the master is still idle.")
        self.step.genInfo("Config eBGP peer in SP2 and verify the eBGP peer is established.")
        if self.beyond821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp asn 100',
                          'bgp neighbor %s remote-as 1000' % self.crouter_vrrp_ip,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.crouter_vrrp_ip,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.crouter_vrrp_ip,
                          'bgp enable']
        else:
            self.ospfc=['bgp disable', 'ospf disable', 'bgp asn 100', 'bgp neighbor %s remote-as 1000 branch' % self.crouter_vrrp_ip, 'bgp enable']
        self.sp2.config_SP_OSPF(self.ospfc)        
        self.step.genStep("Verify SP2, VRB10 eBGP is established ")     
        bgpup=self.sp2.ChkBGPState(self.crouter_vrrp_ip)
        if bgpup == 1:
            self.step.genInfo(' == SP2 ebgp with VRB10 is UP.')
        else:
            self.step.genInfo('== SP2 ebgp with VRB10 is NOT up. ==')
            assert_equal(bgpup, '1')
            
            

    def __crouter_redistribute_to_SP(self):
        #redistribute connect to ECVB in VR10 and VR11
        vrc1=['config t', 'router bgp 1000', 'redistribute connect', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)              
        
 
        vrc1=['config t', 'router bgp 1000', 'redistribute connect', 'exit', 'exit']
        for x in vrc1:
            self.vrs[1]['vr_sess'].execute(x)     
            
    def check_SP_has_route(self):
        found = 0
        self.step.genStep(" Check destination route %s is in SP2 route table" % self.crouter_vrrp_ip_to_tg)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp2.Show_Subnet_Dump(self.crouterVRRPtoTG_with_zero, countPerSec=True)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)        
            raise AssertionError (" == Not find %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)    


    def Reset_BGP(self):
        self.ospfc=['bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)
        time.sleep(3)
        self.ospfc=['bgp enable']
        self.sp2.config_SP_OSPF(self.ospfc)
        time.sleep(3)        
        bgpup=self.sp2.ChkBGPState(self.crouter_vrrp_ip)
        if bgpup == 1:
            self.step.genInfo(' == SP2 ebgp with VRB10 is UP.')
        else:
            self.step.genInfo('== SP2 ebgp with VRB10 is NOT up. ==')
            assert_equal(bgpup, '1') 


    def Reboot_VR_master(self):    
        v1 = self.vrs[0]['vr_sess'].execute("write", timeout=180)
        self.step.genInfo(v1)  
        self.step.genInfo("Waiting the building config to finish...10 seconds.")
        time.sleep(5)
        v3 = self.vrs[0]['vr_sess'].execute("reload in 1 \r", timeout=180)
        #self.step.genInfo("Waiting 5 minutute for VR to boot up.")

            
    def Reboot_VR_backup(self):    
        v1 = self.vrs[1]['vr_sess'].execute("write")
        self.step.genInfo(v1)  
        self.step.genInfo("Waiting the building config to finish...10 seconds.")
        time.sleep(5)
        v3 = self.vrs[1]['vr_sess'].execute("reload in 1 \r")


    def RebootSP2(self):
        self.ospfc=['bgp graceful-restart max-restart-time 120', 'bgp graceful-restart stale-path-time 150', 'no bgp graceful-restart enable', 'no bgp asn 100', 'no bgp neighbor %s ' % self.crouter_vrrp_ip, 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.spsessions[1].execute('config t')
        self.spsessions[1].execute('write mem')
        time.sleep(2)
        self.spsessions[1].execute('reboot')
        self.step.genInfo(" Waiting SP2 rebooting .... ")
        time.sleep(120)
        self.spsessions[1].close()
        self.spsessions[1] = ApplianceSession(self.sps[1])
        out2 = self.spsessions[1].execute('show version')
        self.step.genInfo(out2)
        return self.spsessions[1]
        
    def __enable_BGP_GracefulRestart_Appliance(self):                    
        self.ospfc=['bgp graceful-restart enable', 'bgp graceful-restart stale-path-time 150', 'bgp graceful-restart max-restart-time 120']
        self.sp2.config_SP_OSPF(self.ospfc)   
        
