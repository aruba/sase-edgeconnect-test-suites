# coding=utf-8
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
from testsuites.system.common.TelnetTools import *
from testsuites.system.common.OSPF_SP_lib import *
from testsuites.system.common.OSPF_VR_lib import *
from testsuites.system.common.system_mega_tun_helpers import *
from testsuites.system.common.system_helpers import *
from testsuites.system.common.Flowlib import *
from conftest import assert_equal
import time
import pdb
from testsuites.system.common.system_helpers import FlowsHelpers

class SystemVxoaBGPGracefulRestart(FlowsHelpers, unittest.TestCase):
#class SystemVxoaBGPGracefulRestart(TestCase):
    """
    Testbed is AdminDistanceBGPGracefulRestart
    Steps of this template:
    1) Cleanup appliance, VR10, VR11 routing protocol if there is any and make sure interface admin up.
    2) Create vrrp and bgp in appliance ECVB and VR10, VR11.
    3) teardown
    author: cchao
    """
    def init(self):
        pass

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
        self.vrb15_g4 = self.tb_params['VR15-g4']
        self.step.genInfo( "self.vrb15_g4 = %s " % self.vrb15_g4)   
        self.vrb15g4, self.vrb15g4_zero=self.sp1.SPNetwork(self.tb_params['VR15-g4'])
        self.vrb15g4_with_zero = self.vrb15g4_zero + '/24'         
        self.step.genInfo("self.vrb15g2: %s, self.vrb15g2_zero: %s, self.vrb15g2_with_zero: %s" % (self.vrb15g2, self.vrb15g2_zero, self.vrb15g2_with_zero))
        self.step.genInfo("self.vrb15g3: %s, self.vrb15g3_zero: %s, self.vrb15g3_with_zero: %s" % (self.vrb15g3, self.vrb15g3_zero, self.vrb15g3_with_zero))   
        self.step.genInfo("self.vrb15g4: %s, self.vrb15g4_zero: %s, self.vrb15g4_with_zero: %s" % (self.vrb15g4, self.vrb15g4_zero, self.vrb15g4_with_zero))          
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
        self.crouterVRRPIP_with_zero = self.crouterVRRPIP_zero + '/24'
        self.step.genInfo("self.crouterVRRPIP : %s , self.crouterVRRPIP_zero : %s , self.crouterVRRPIP_with_zero : %s" % (self.crouterVRRPIP, self.crouterVRRPIP_zero, self.crouterVRRPIP_with_zero))

        self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        self.crouterVRRPtoTG_with_zero = self.crouterVRRPtoTG_zero + '/24'
        self.step.genInfo("self.crouterVRRPtoTG : %s , self.crouterVRRPtoTG_zero : %s , self.crouterVRRPtoTG_with_zero : %s" % (self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero, self.crouterVRRPtoTG_with_zero))  
        

        """
        self.crouter_vrrp_ip = '<redacted-ip>'
        self.crouter_vrrp_ip_to_tg = '<redacted-ip>'
        
        self.crouterVRRPIP, self.crouterVRRPIP_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip)
        self.crouterVRRPIP_with_zero =  self.crouterVRRPIP_zero + '/24'  

        self.crouterVRRPtoTG, self.crouterVRRPtoTG_zero = self.sp1.SPNetwork(self.crouter_vrrp_ip_to_tg)
        self.crouterVRRPtoTG_with_zero =  self.crouterVRRPtoTG_zero + '/24'  
        """

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")
        self.version821 = compareApplianceVersion(self.spsessions[0], '8.2.1')  # self.vxoa_version.startswith('8.2.1')

        self.init()

    def systemVxoaBGPGracefulRestartTemp(self):
        self.__cleanup_ping()
        self.__cleanup_overlay()
        self.__original_AD_values()
  

        self.step.genStep("Config VRRP in VR10 and VR11")
        self.__configVRRP_cisco_Routers()
        #v1 = self.vrs[0]['vr_sess'].execute("enable")
        #v1 = self.vrs[0]['vr_sess'].execute("terminal length 0")
        #v1 = self.vrs[1]['vr_sess'].execute("enable")
        #v1 = self.vrs[1]['vr_sess'].execute("terminal length 0")        
        
        #self.__check_pings()
        self.__buildOverlay()
        self.__ConfigEBGP_appliance_crouter_and_verify_establish()
        self.__check_master_has_bgp_establish()            
        self.__enable_BGP_GracefulRestart_Appliance()
        self.__crouter_redistribute_to_SP()
        self.check_SP_has_route()
        

    def __cleanup_ping(self):
        self.tgs[0]['tgsess'].execute("killall -9 ping")
        
    def __cleanup_overlay(self):
        self.ol = "OTest7"   
        #get how many appliance and get the appliances are for this test case
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent = 4))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['bgpreg-ecva', 'bgpreg-ecvb']]]
        self.step.genInfo("Here is self.nepks_selected : %s " % self.nepks_selected)
        
        #delete the overlay applied on appliance      
        ol_applied_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION)
        self.step.genInfo("THE value of ol_applied_data : %s" % ol_applied_data)
        for ol_id in ol_applied_data:
            if len(ol_applied_data[ol_id]) > 0:
                for nepk_id in ol_applied_data[ol_id]:
                    if nepk_id in self.nepks_selected:
                        self.gmsrest.removeApplyOverlay(nepk=nepk_id, overlayid=ol_id)        

        #get the existing overlay id                
        ols = self.gmsrest.getOverlays()
        self.step.genInfo(json.dumps(ols, indent=4))
        ids = [x['id'] for x in ols]
        self.step.genInfo("Here is ids : %s" % ids)
        self.ids_select = [x['id'] for x in [x for x in ols if x['name'] == self.ol]]
        self.step.genInfo("Here is self.ids_select : %s" % self.ids_select)

        #delete the overlay which has the same same as the one will be created in the next step.                
        for id in self.ids_select:
            self.gmsrest.delOverlays(id=id)

            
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


    def __buildOverlay(self):
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        
        self.acl_name = "anything"
        self.ol = 'OTest7' 
        spip1 = self.sps[0]["mgmt_addr"]
        spip2 = self.sps[1]["mgmt_addr"]        
        self.__original_AD_values()
        
        self.sp1.remove_label()
        self.sp2.remove_label()  
        self.__cleanup_ping()        
        self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.sp2.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])  
        
        subnet_data = {
                          "ipv4": [
                            (lab_credentials.get('ip_0449') + "/8"),
                            (lab_credentials.get('ip_3021') + "/16"),
                    
                          ],
                          "ipv6": [
                            (lab_credentials.get('ip6_0836') + "/16")
                          ],
                          "nonDefaultRoutes": "true"
                      }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data) 
        
         # TO SET THE APPLIANCE INTERFACE TO LABEL    
        self.step.genStep(" SET THE APPLIANCEs INTERFACE TO LABEL. ") 
        self.ospfc=['system router rtr4 ip %s label 1' % self.sp1_wan0 ]
        self.sp1.config_SP_OSPF(self.ospfc) 
        self.ospfc=['system router rtr5 ip %s label 2' % self.sp1_wan1 ]
        self.sp1.config_SP_OSPF(self.ospfc)         

        self.ospfc=['system router rtr4 ip %s label 1' % self.sp2_wan0 ]
        self.sp2.config_SP_OSPF(self.ospfc) 
        
        #create acl in appliances
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        
        #create overlay AnyTraffic , appliance ACL, and apply overlay to appliance
        self.step.genStep(" CREATE OVERLAY AnyTraffic, appliance ACL, AND APPLY OVERLAY TO APPLIANCE. ")
        wanlabel = self.gmsrest.getWANLabels()
        self.step.genInfo(wanlabel) 
        
        self.__cleanup_Overlay(self.ol)        
        deleteTunnel(self.spsessions)    
        
        data = {"name": self.ol, "match": {"acl": self.acl_name},
                'boostTraffic': False,

                "overlayFallbackOption": 2,
                "wanPorts": {"primary": [1],
                             "backup": []},
                "internetPolicy": {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                    "localBreakout": {
                                           "primary": ["2"],"backup": [] }                
                }
               }                                     
                        
        
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent = 4))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['bgpreg-ecva', 'bgpreg-ecvb']]]
        self.gmsrest.addApplyOverlays(nepk= self.nepks_selected, overlayid=self.ol_id)    
        
        #check overlay is up
        self.step.genStep(" CHECK OVERLAY IS UP. ")
        
        #self.flowHelp.verifyTunnelsUpCount(self.spsessions, 3, loops=40, interval=20, passthroughinclude=True)
        #self.flowHelp.verifyTunnelsUpCount([self.spsessions[0]], 4, loops=40, interval=20, passthroughinclude=True)
        self.verifyTunnelsUpCount([self.spsessions[0]], 2)
        self.verifyTunnelsUpCount([self.spsessions[1]], 2)

        if self.version821:
            self.step.genStep(" Config SP redistribute ospf,bgp routes to peer.")
            self.sp1.createRoutemapSub(self.sps[0], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.sp2.createRoutemapSub(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.spsessions[0].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
            self.spsessions[1].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
        else:
            # enable wan, lan subnet share in both SPs.
            self.ospfc=['system auto-subnet add-local-lan enable', 'system auto-subnet add-local-wan enable', 'system auto-subnet enable']
            self.sp2.config_SP_OSPF(self.ospfc)

            self.ospfc=['system auto-subnet add-local-lan enable', 'system auto-subnet add-local-wan enable', 'system auto-subnet enable']
            self.sp1.config_SP_OSPF(self.ospfc)

            self.ospfc=['system auto-subnet bgp-redistribute enable']
            self.sp2.config_SP_OSPF(self.ospfc)

        #create static route to self.tga1_eth1 in SP1 and advertize to SP2
        self.step.genStep(" Config static route to self.tga1_eth1 in SP1 and advertize to SP2. ")
        self.ospfc=['subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra2_g2) ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['subnet %s nexthop %s advertize enable' % (self.tga1Eth1_with_zero, self.vra2_g2) ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['subnet %s nexthop %s advertize-bgp disable' % (self.tga1Eth1_with_zero, self.vra2_g2) ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['subnet %s nexthop %s advertize-ospf disable' % (self.tga1Eth1_with_zero, self.vra2_g2) ]
        self.sp1.config_SP_OSPF(self.ospfc)

    def __cleanup_Overlay(self, ol):     
        self.ol = ol   
        #get how many appliance and get the appliances are for this test case
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent = 4))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['bgpreg-ecva', 'bgpreg-ecvb']]]
        self.step.genInfo("Here is self.nepks_selected : %s " % self.nepks_selected)
        
        #delete the overlay applied on appliance      
        ol_applied_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION)
        self.step.genInfo("THE value of ol_applied_data : %s" % ol_applied_data)
        for ol_id in ol_applied_data:
            if len(ol_applied_data[ol_id]) > 0:
                for nepk_id in ol_applied_data[ol_id]:
                    if nepk_id in self.nepks_selected:
                        self.gmsrest.removeApplyOverlay(nepk=nepk_id, overlayid=ol_id)        

        #get the existing overlay id                
        ols = self.gmsrest.getOverlays()
        self.step.genInfo(json.dumps(ols, indent=4))
        ids = [x['id'] for x in ols]
        self.step.genInfo("Here is ids : %s" % ids)
        self.ids_select = [x['id'] for x in [x for x in ols if x['name'] == self.ol]]
        self.step.genInfo("Here is self.ids_select : %s" % self.ids_select)

        #delete the overlay which has the same same as the one will be created in the next step.                
        for id in self.ids_select:
            self.gmsrest.delOverlays(id=id)        
        
        
        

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
        if self.version821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp2routerid, 'bgp asn 100',
                          'bgp neighbor %s remote-as 1000' % self.crouter_vrrp_ip,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.crouter_vrrp_ip,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.crouter_vrrp_ip,
                          'bgp enable']
        else:
            self.ospfc=['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp2routerid, 'bgp asn 100', 'bgp neighbor %s remote-as 1000 branch' % self.crouter_vrrp_ip, 'bgp enable']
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
            flag1 = self.sp2.Show_Subnet_Dump(self.crouterVRRPtoTG_with_zero)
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

    def CHECK_SP1_HAS_Route(self):
        found = 0
        self.step.genStep(" Check destination route %s is in SP1 route table" % self.crouter_vrrp_ip_to_tg)
        for x in range(24):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.crouterVRRPtoTG_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)        
            raise AssertionError (" == Not find %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)

    def __check_pings(self):    
        self.fail = 0
        
        v1 = self.vrs[0]['vr_sess'].execute("ping %s" % self.crouter_vrrp_ip)
        self.step.genInfo(v1) 
        m1 = re.search(r'Success rate is (\d+) percent', v1)
        if m1 != None and m1.group(1) != '0':
            self.step.genInfo("m1.group(1): %s" % m1.group(1))
            self.step.genInfo("VR10 can ping the VRRP virtual ip to ECVB.")
        else:           
            self.fail = self.fail + 1
            self.step.genInfo(" VR10 can NOT ping the VRRP virtual ip to ECVB." )
            
        self.step.genInfo("VAlue of self.fail: %s" % self.fail)                
            
        v1 = self.vrs[1]['vr_sess'].execute("ping %s" % self.crouter_vrrp_ip)
        self.step.genInfo(v1) 
        m1 = re.search(r'Success rate is (\d+) percent', v1)
        if m1 != None and m1.group(1) != '0':
            self.step.genInfo("VR11 can ping the VRRP virtual ip to ECVB.")
        else:
            self.fail = self.fail + 1
            self.step.genInfo(" VR11 can NOT ping the VRRP virtual ip to ECVB." )
        self.step.genInfo("VAlue of self.fail: %s" % self.fail)
            
        
        v1 = self.vrs[0]['vr_sess'].execute("ping %s" % self.crouter_vrrp_ip_to_tg)
        self.step.genInfo(v1) 
        m1 = re.search(r'Success rate is (\d+) percent', v1)
        if m1 != None and m1.group(1) != '0':
            self.step.genInfo("VR10 can ping the VRRP virtual ip to TGB1.")
        else:
            self.fail = self.fail + 1
            self.step.genInfo(" VR10 can NOT ping the VRRP virtual ip to tgb1." )
        self.step.genInfo("VAlue of self.fail: %s" % self.fail)                
            
        v1 = self.vrs[1]['vr_sess'].execute("ping %s" % self.crouter_vrrp_ip_to_tg)
        self.step.genInfo(v1) 
        m1 = re.search(r'Success rate is (\d+) percent', v1)
        if m1 != None and m1.group(1) != '0':
            self.step.genInfo("VR11 can ping the VRRP virtual ip to tgb1.")
        else:
            self.fail = self.fail + 1
            self.step.genInfo(" VR11 can NOT ping the VRRP virtual ip to tgb1." )    
        self.step.genInfo("VAlue of self.fai: %s" % self.fail)    
         

                 
        v1 = self.vrs[0]['vr_sess'].execute("ping %s" % self.tgb1_eth1)
        self.step.genInfo(v1) 
        m1 = re.search(r'Success rate is (\d+) percent', v1)
        if m1 != None and m1.group(1) != '0':
            self.step.genInfo("VR10 can ping TGB1 eth1.")
        else:
            self.fail = self.fail + 1
            self.step.genInfo(" VR10 can NOT ping tgb1 eth1." )
        self.step.genInfo("VAlue of self.fai: %s" % self.fail)                
            
        v1 = self.vrs[1]['vr_sess'].execute("ping %s" % self.tgb1_eth1)
        self.step.genInfo(v1) 
        m1 = re.search(r'Success rate is (\d+) percent', v1)
        if m1 != None and m1.group(1) != '0':
            self.step.genInfo("VR11 can ping tgb1 eth1.")
        else:
            self.fail = self.fail + 1
            self.step.genInfo(" VR11 can NOT ping tgb1 eth1." )                
        self.step.genInfo("VAlue of self.fai: %s" % self.fail)    
               
        out10 = self.tgs[1]['tgsess'].execute("nohup ping %s -c 9000 &" % self.crouter_vrrp_ip_to_tg)
        time.sleep(3)
        self.tgs[1]['tgsess'].execute("killall -9 ping")



        
        '''    
        #v2 = self.spsessions[1].execute("ping -I lan0 %s" % self.crouter_vrrp_ip)
        #self.step.genInfo(v2)
        #self.spsessions[1].execute("_spsshell")
        #self.spsessions[1].execute("killall -9 ping")
        #self.spsessions[1].execute("cli")
        v3 = self.spsessions[1].execute("show arp")
        self.step.genInfo(v3)
        self.v3a = v3.split('\n')
        for x in self.v3a:
            m = re.search(r'%s' % self.crouter_vrrp_ip, x)
            if m != None:
                self.step.genInfo(x)
                m1 =re.search(r'REACHABLE', x)
                if m1 != None:
                    self.step.genInfo(" Appliance can reach cisco router VRRP virtual ip.")
                else:
                    self.fail = self.fail + 1
                    self.step.genInfo(" Appliance can NOT reach cisco router VRRP virtual ip.")
                    
        self.step.genInfo("VAlue of self.fail: %s" % self.fail)
        
      
        '''
        if self.fail > 0:
            self.step.genInfo("value of self.fail : %s" % self.fail)
            raise AssertionError (" At least one or more ping fail.")
        
            
    

    def __check_master_has_bgp_establish(self):
        self.step.genStep(" In VRB10 to check bgp is established , not idle because VRB10 is VRRP master . ")
        self.cflag1 = self.cflag2 = 0
        #v100 = self.vrs[0]['vr_sess'].execute("show version")
        v100 = self.vrs[0]['vr_sess'].execute("show ip bgp neighbor %s" % self.sp2_lan0, timeout=180)
        v100 = self.vrs[0]['vr_sess'].execute("show ip bgp neighbor %s" % self.sp2_lan0, timeout=180)
        self.step.genInfo("  Start here............................................... ")
        self.step.genInfo(v100)
        self.step.genInfo("  End here ............................................ ")
        m1 = re.search(r'BGP state = (Established),', v100)
        self.step.genInfo(m1)
        if m1 != None:
            if m1.group(1) == "Established":
                self.step.genInfo(" VR10 BGP is established with SP2.")
                self.cflag1 = 1
        else:
            self.step.genInfo(" not match bgp establish ")        
        
        #v200 = self.vrs[0]['vr_sess'].execute("show version")
        v200 = self.vrs[0]['vr_sess'].execute("show vrrp brief")
        v200 = self.vrs[0]['vr_sess'].execute("show vrrp brief", timeout=180)
        self.step.genInfo(" ======---------------- show vrrp brief start here ----------------------============= ")
        self.step.genInfo(v200)
        self.step.genInfo(" ======---------------- show vrrp brief end here ----------------------============= ")
        v300 = v200.split("\n")
        for x in v300:
            self.step.genInfo(x)
            m2 = re.search(r'Gi2.*(Master)', x)
            if m2 != None:
                self.step.genInfo(" VR10 VRRP with SP2 is master.")
                self.cflag2 = 1
                break
            #else:
            #    self.step.genInfo(" VR10 VRRP should be master with SP2, but it is not.")
        
        self.step.genInfo("flag1: %s, flag2: %s" % (self.cflag1, self.cflag2))
        if self.cflag1 == 1 and self.cflag2 == 1:
            self.step.genInfo("VR10 is vrrp master and SP2 bgp is established with it. It is correct.")
            okstatus = 1
        else:
            self.step.genInfo("VR10 should be master and should bgp establish with VR10")
            raise AssertionError(" VR10 should be master and should bgp establish with VR10")
            
            

    def __enable_BGP_GracefulRestart_Appliance(self):                    
        self.ospfc=['bgp graceful-restart enable', 'bgp graceful-restart stale-path-time 150', 'bgp graceful-restart max-restart-time 120']
        self.sp2.config_SP_OSPF(self.ospfc)   


    def Regain_VR1_Login_handle(self):    
        #v1 = self.vrs[0]['vr_sess'].execute("write")
        #self.step.genInfo(v1)  
        #self.step.genInfo("Waiting the building config to finish...10 seconds.")
        #time.sleep(5)
        #v3 = self.vrs[0]['vr_sess'].execute("reload in 1 \r")
        self.step.genInfo("Waiting 5 minutute for VR to boot up.")
        time.sleep(300)
        y = 0
        while y < 20:
            time.sleep(5)
            
            self.vr10=createSpecificVRInfo(["VR10"]) 
            self.step.genInfo(self.vr10)
            if self.vr10 == None or len(self.vr10) == 0:
                y = y+ 1
            else:
                y = 100
            self.step.genInfo("value of y: %s" % y)    
        v1 = self.vr10[0]['vr_sess'].execute("enable", timeout=180)
        self.step.genInfo(v1)
        v2 = self.vr10[0]['vr_sess'].execute("terminal length 0", timeout=180)
        self.step.genInfo(v2)
        out1 = self.vr10[0]['vr_sess'].execute("show run", timeout=180)   
        self.step.genInfo(out1)        
        return self.vr10        


    def Regain_VR2_Login_handle(self):    
        #v1 = self.vrs[0]['vr_sess'].execute("write")
        #self.step.genInfo(v1)  
        #self.step.genInfo("Waiting the building config to finish...10 seconds.")
        #time.sleep(5)
        #v3 = self.vrs[0]['vr_sess'].execute("reload in 1 \r")
        self.step.genInfo("Waiting 5 minutute for VR to boot up.")
        time.sleep(300)
        y = 0
        while y < 20:
            time.sleep(5)
            
            self.vr11=createSpecificVRInfo(["VR11"]) 
            self.step.genInfo(self.vr11)
            if self.vr11 == None or len(self.vr11) == 0:
                y = y+ 1
            else:
                y = 100
            self.step.genInfo("value of y: %s" % y)    
        v1 = self.vr11[0]['vr_sess'].execute("enable", timeout=180)
        self.step.genInfo(v1)
        v2 = self.vr11[0]['vr_sess'].execute("terminal length 0", timeout=180)
        self.step.genInfo(v2)
        out1 = self.vr11[0]['vr_sess'].execute("show run", timeout=180)   
        self.step.genInfo(out1)        
        return self.vr11                
        
        
    def Reboot_specific_VR(self, thevr):
        v1 = thevr['vr_sess'].execute("write")
        self.step.genInfo(v1)  
        self.step.genInfo("Waiting the building config to finish...10 seconds.")
        time.sleep(5)
        v3 = thevr['vr_sess'].execute("reload in 1 \r")            
        
        
        
        
        
    def Reboot_VR_master(self):    
        v1 = self.vrs[0]['vr_sess'].execute("write", timeout=180)
        self.step.genInfo(v1)  
        self.step.genInfo("Waiting the building config to finish...10 seconds.")
        time.sleep(5)
        v3 = self.vrs[0]['vr_sess'].execute("reload in 1 \r", timeout=180)
        #self.step.genInfo("Waiting 5 minutute for VR to boot up.")
        '''
        time.sleep(300)
        y = 0
        while y < 20:
            time.sleep(5)
            
            self.vr10=createSpecificVRInfo(["VR10"]) 
            self.step.genInfo(self.vr10)
            if self.vr10 == None or len(self.vr10) == 0:
                y = y+ 1
            else:
                y = 100
            self.step.genInfo("value of y: %s" % y)    
        v1 = self.vr10[0]['vr_sess'].execute("enable")
        self.step.genInfo(v1)
        v2 = self.vr10[0]['vr_sess'].execute("terminal length 0")
        self.step.genInfo(v2)
        out1 = self.vr10[0]['vr_sess'].execute("show run")   
        self.step.genInfo(out1)        
        return self.vr10        
        '''

    def Reboot_VR_backup(self):    
        v1 = self.vrs[1]['vr_sess'].execute("write")
        self.step.genInfo(v1)  
        self.step.genInfo("Waiting the building config to finish...10 seconds.")
        time.sleep(5)
        v3 = self.vrs[1]['vr_sess'].execute("reload in 1 \r")
        
        
        
    def check_SP_has_NOroute_in_TestCase(self):
        found = 0
        self.step.genStep(" Check destination route %s is NOT in SP2 route table" % self.crouter_vrrp_ip_to_tg)
        y=0
        while y < 30:
            
            time.sleep(5)
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp2.Show_Subnet_Dump(self.crouterVRRPtoTG_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)
                y = 100
                found = 1
                break
            else:
                y = y+1
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)
        
        if found == 0:
            self.step.genInfo(" Still Found %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)        
            raise AssertionError (" == Still Found %s in SP2 subnet route table " % self.crouterVRRPtoTG_with_zero)    

            
    def CHECK_SP1_HAS_NOroute_in_TestCase(self):
        found = 0
        self.step.genStep(" Check destination route %s is NOT in SP1 route table" % self.crouter_vrrp_ip_to_tg)
        y=0
        while y < 30:
      
            time.sleep(5)
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.crouterVRRPtoTG_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" Not find %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)
                y = 100
                found = 1
                break
            else:
                y = y+1
                self.step.genInfo(" Found %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)
            
        if found == 0:
            self.step.genInfo(" Still Found %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)        
            raise AssertionError (" == Still Found %s in SP1 subnet route table " % self.crouterVRRPtoTG_with_zero)    
            
            
    def Compare_SP1WanOut_SP1WanIn(self, sp1wout, sp2win):
        self.cflag1 = 0
        if sp1wout == sp2win:
            self.cflag1 = 1
            self.step.genInfo(" SP1 wan out is equal to SP2 wan in. ")
        elif sp1wout > sp2win:
            self.cflag1 = 2
            self.step.genInfo(" SP1 wan out is bigger than SP2 wan in. ")
        else:
            self.cflag1 = 3
            self.step.genInfo(" SP1 wan out is smaller than SP2 wan in. ")        
        return self.cflag1    
 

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
 
 

    def tearDown(self):
        self.__cleanup_ping()
        self.__cleanup_Overlay(self.ol)
        self.ospfc=['no system router rtr4 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc=['no system router rtr4 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc=['no system router rtr5 ip %s label' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc)

        if len(self.vr_names) >0:
            self.vrs = createSpecificVRInfo(self.vr_names)

        vrc4=['config t', 'no router bgp 1000']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)
            
        vrc5=['config t', 'no router bgp 1000']
        for x in vrc5:
            self.vrs[1]['vr_sess'].execute(x)
                
        self.ospfc=['no bgp graceful-restart enable', 'no bgp asn 100', 'no bgp 1000', 'no bgp neighbor %s ' % self.crouter_vrrp_ip, 'bgp disable']
        self.sp2.config_SP_OSPF(self.ospfc)
        
        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()



    def checkSP2_has_ospf_route(self):
        found = 0
        self.step.genStep(" Check SP2 route table has %s OSPF route. " % self.vrb13g3_with_zero)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp2.Show_Subnet_Dump(self.vrb13g3_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)        
            raise AssertionError (" == Not find %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)        



    def checkSP1_has_ospf_route(self):
        found = 0
        self.step.genStep(" Check SP2 route table has %s OSPF route. " % self.vrb13g3_with_zero)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.vrb13g3_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)        
            raise AssertionError (" == Not find %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)   



    def checkSP1_hasNO_ospf_route(self):
        found = 0
        self.step.genStep(" Check SP2 route table has %s OSPF route. " % self.vrb13g3_with_zero)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.vrb13g3_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" Not find %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Still found %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)
        if found == 0:
            self.step.genInfo(" Still found %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)        
            raise AssertionError (" == Still found %s OSPF route in SP2 route table " % self.vrb13g3_with_zero)             
            

            

    def checkSP2Lan0_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Lan0 route %s is in SP1 route table" % self.sp2Lan0_with_zero)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Lan0_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s which is SP2 Lan0 in SP1 subnet route table " % self.sp2Lan0_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s which is SP2 Lan0 in SP1 subnet route table " % self.sp2Lan0_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s which is SP2 Lan0 in SP1 subnet route table " % self.sp2Lan0_with_zero)        
            raise AssertionError (" == Not find %s which is SP2 Lan0 in SP1 subnet route table " % self.sp2Lan0_with_zero)    
                


    def checkSP2Lan1_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Lan1 route %s is in SP1 route table" % self.sp2Lan1_with_zero)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Lan1_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s which is SP2 Lan1 in SP1 subnet route table " % self.sp2Lan1_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s which is SP2 Lan1 in SP1 subnet route table " % self.sp2Lan1_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s which is SP2 Lan1 in SP1 subnet route table " % self.sp2Lan1_with_zero)        
            raise AssertionError (" == Not find %s which is SP2 Lan1 in SP1 subnet route table " % self.sp2Lan1_with_zero)  



            
    def checkSP2Lan2_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Lan2 route %s is in SP1 route table" % self.sp2Lan2_with_zero)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Lan2_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s which is SP2 Lan2 in SP1 subnet route table " % self.sp2Lan2_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s which is SP2 Lan2 in SP1 subnet route table " % self.sp2Lan2_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s which is SP2 Lan2 in SP1 subnet route table " % self.sp2Lan2_with_zero)        
            raise AssertionError (" == Not find %s which is SP2 Lan2 in SP1 subnet route table " % self.sp2Lan2_with_zero)            
            
            
            
            
            
            
            
            
            
            



    def checkSP2Lan0_NOT_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Lan0 route %s is NOT in SP1 route table" % self.sp2Lan0_with_zero)
        for x in range(24):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Lan0_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" NOT find %s which is SP2 Lan0 in SP1 subnet route table " % self.sp2Lan0_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Still found %s which is SP2 Lan0 in SP1 subnet route table " % self.sp2Lan0_with_zero)
        if found == 0:
            self.step.genInfo(" Still found %s which is SP2 Lan0 in SP1 subnet route table " % self.sp2Lan0_with_zero)        
            raise AssertionError (" == Still found %s which is SP2 Lan0 in SP1 subnet route table " % self.sp2Lan0_with_zero)    

            

    def checkSP2Lan1_NOT_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Lan1 route %s is NOT in SP1 route table" % self.sp2Lan1_with_zero)
        for x in range(24):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Lan1_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" NOT find %s which is SP2 Lan1 in SP1 subnet route table " % self.sp2Lan1_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Still found %s which is SP2 Lan1 in SP1 subnet route table " % self.sp2Lan1_with_zero)
        if found == 0:
            self.step.genInfo(" Still found %s which is SP2 Lan1 in SP1 subnet route table " % self.sp2Lan1_with_zero)        
            raise AssertionError (" == Still found %s which is SP2 Lan1 in SP1 subnet route table " % self.sp2Lan1_with_zero)  



            
    def checkSP2Lan2_NOT_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Lan2 route %s is NOT in SP1 route table" % self.sp2Lan2_with_zero)
        for x in range(24):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Lan2_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" NOT find %s which is SP2 Lan2 in SP1 subnet route table " % self.sp2Lan2_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Still found  %s which is SP2 Lan2 in SP1 subnet route table " % self.sp2Lan2_with_zero)
        if found == 0:
            self.step.genInfo(" Still found  %s which is SP2 Lan2 in SP1 subnet route table " % self.sp2Lan2_with_zero)        
            raise AssertionError (" == Still found %s which is SP2 Lan2 in SP1 subnet route table " % self.sp2Lan2_with_zero)    




            
            
            
            
            
            
            
            
                
    def checkSP2Wan0_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Wan0 route %s is in SP1 route table" % self.sp2Wan0_with_zero)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Wan0_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s which is SP2Wan0 in SP1 subnet route table " % self.sp2Wan0_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s which is SP2 Wan0 in SP1 subnet route table " % self.sp2Wan0_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s which is SP2 Wan0 in SP1 subnet route table " % self.sp2Wan0_with_zero)        
            raise AssertionError (" == Not find %s which is SP2 Wan0 in SP1 subnet route table " % self.sp2Wan0_with_zero)    
                


    def checkSP2Wan1_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Wan1 route %s is in SP1 route table" % self.sp2Wan1_with_zero)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Wan1_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s which is SP2 Wan1 in SP1 subnet route table " % self.sp2Wan1_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s which is SP2 Wan1 in SP1 subnet route table " % self.sp2Wan1_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s which is SP2 Wan1 in SP1 subnet route table " % self.sp2Wan1_with_zero)        
            raise AssertionError (" == Not find %s which is SP2 Wan1 in SP1 subnet route table " % self.sp2Wan1_with_zero)  



            
    def checkSP2Wan2_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Wan2 route %s is in SP1 route table" % self.sp2Wan2_with_zero)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Wan2_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s which is SP2 Wan2 in SP1 subnet route table " % self.sp2Wan2_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s which is SP2 Wan2 in SP1 subnet route table " % self.sp2Wan2_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s which is SP2 Wan2 in SP1 subnet route table " % self.sp2Wan2_with_zero)        
            raise AssertionError (" == Not find %s which is SP2 Wan2 in SP1 subnet route table " % self.sp2Wan2_with_zero)            
            









    def checkSP2Wan0_NOT_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Wan0 route %s is NOT in SP1 route table" % self.sp2Wan0_with_zero)
        for x in range(24):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Wan0_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" NOT find %s which is SP2 Wan0 in SP1 subnet route table " % self.sp2Wan0_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Still found %s which is SP2 Wan0 in SP1 subnet route table " % self.sp2Wan0_with_zero)
        if found == 0:
            self.step.genInfo(" Still found %s which is SP2 Wan0 in SP1 subnet route table " % self.sp2Wan0_with_zero)        
            raise AssertionError (" == Still found %s which is SP2 Wan0 in SP1 subnet route table " % self.sp2Wan0_with_zero)    

            

    def checkSP2Wan1_NOT_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Wan1 route %s is NOT in SP1 route table" % self.sp2Wan1_with_zero)
        for x in range(24):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Wan1_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" NOT find %s which is SP2 Wan1 in SP1 subnet route table " % self.sp2Wan1_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Still found %s which is SP2 Wan1 in SP1 subnet route table " % self.sp2Wan1_with_zero)
        if found == 0:
            self.step.genInfo(" Still found %s which is SP2 Wan1 in SP1 subnet route table " % self.sp2Wan1_with_zero)        
            raise AssertionError (" == Still found %s which is SP2 Wan1 in SP1 subnet route table " % self.sp2Wan1_with_zero)  



            
    def checkSP2Wan2_NOT_inSP1RouteTable(self):
        found = 0
        self.step.genStep(" Check SP2 Wan2 route %s is NOT in SP1 route table" % self.sp2Wan2_with_zero)
        for x in range(24):
            self.step.genInfo(" ======================================================= ")
            #self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.sp2Wan2_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" NOT find %s which is SP2 Wan2 in SP1 subnet route table " % self.sp2Wan2_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Still found  %s which is SP2 Wan2 in SP1 subnet route table " % self.sp2Wan2_with_zero)
        if found == 0:
            self.step.genInfo(" Still found  %s which is SP2 Wan2 in SP1 subnet route table " % self.sp2Wan2_with_zero)        
            raise AssertionError (" == Still found %s which is SP2 Wan2 in SP1 subnet route table " % self.sp2Wan2_with_zero)    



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









