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


class SystemVxoaBGPASPropagate(FlowsHelpers, unittest.TestCase):
    """
    Testbed is AdminDistanceBGPGracefulRestart
    Steps of this template:
    1) 
    2) 
    3) teardown
    author: cchao
    """

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sp_name = ['ECVA', 'ECVB']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
            # self.step.genInfo( " *** *** *** ")
            self.step.genInfo("%s" % self.sps[0])
            self.step.genInfo(" *** *** *** ")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
        self.sp2 = OSPF_SP_lib(self.spsessions[1], self.sps)

        self.gmsrest = GmsRest()

        self.flowHelp = FlowsHelpers()

        self.flowthings = Flowlib()
        self.vrlib = OSPF_VR_lib()
        # self.tgs_name = ['tga1', 'tgb1']
        # self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.sp1_lan0 = self.tb_params['ecva-lan0-ip']
        self.step.genInfo("self.sp1_lan0 = %s" % self.sp1_lan0)
        self.sp1_lan1 = self.tb_params['ecva-lan1-ip']
        self.step.genInfo("self.sp1_lan1 = %s " % self.sp1_lan1)
        self.sp1_lan2 = self.tb_params['ecva-lan2-ip']
        self.step.genInfo("self.sp1_lan2 = %s " % self.sp1_lan2)
        self.sp1_wan0 = self.tb_params['ecva-wan0-ip']
        self.step.genInfo("self.sp1_wan0 = %s " % self.sp1_wan0)
        self.sp1_wan1 = self.tb_params['ecva-wan1-ip']
        self.step.genInfo("self.sp1_wan1 = %s " % self.sp1_wan1)
        self.sp1_wan2 = self.tb_params['ecva-wan2-ip']
        self.step.genInfo("self.sp1_wan2 = %s " % self.sp1_wan2)
        self.lan0, self.lan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan0-ip'])
        self.lan1, self.lan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan1-ip'])
        self.lan2, self.lan2_zero = self.sp1.SPNetwork(self.tb_params['ecva-lan2-ip'])
        self.wan0, self.wan0_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan0-ip'])
        self.wan1, self.wan1_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan1-ip'])
        self.wan2, self.wan2_zero = self.sp1.SPNetwork(self.tb_params['ecva-wan2-ip'])
        self.sp1routerid = self.lan0 + '.100'
        self.sp1Lan0_with_zero = self.lan0_zero + '/24'
        self.sp1Lan1_with_zero = self.lan1_zero + '/24'
        self.sp1Lan2_with_zero = self.lan2_zero + '/24'
        self.sp1Wan0_with_zero = self.wan0_zero + '/24'
        self.sp1Wan1_with_zero = self.wan1_zero + '/24'
        self.sp1Wan2_with_zero = self.wan2_zero + '/24'

        self.sp2_lan0 = self.tb_params['ecvb-lan0-ip']
        self.step.genInfo("self.sp2_lan0 = %s" % self.sp2_lan0)
        self.sp2_lan1 = self.tb_params['ecvb-lan1-ip']
        self.step.genInfo("self.sp2_lan1 = %s " % self.sp2_lan1)
        self.sp2_lan2 = self.tb_params['ecvb-lan2-ip']
        self.step.genInfo("self.sp2_lan2 = %s " % self.sp2_lan2)
        self.sp2_wan0 = self.tb_params['ecvb-wan0-ip']
        self.step.genInfo("self.sp2_wan0 = %s " % self.sp2_wan0)
        self.sp2_wan1 = self.tb_params['ecvb-wan1-ip']
        self.step.genInfo("self.sp2_wan1 = %s " % self.sp2_wan1)
        self.sp2_wan2 = self.tb_params['ecva-wan2-ip']
        self.step.genInfo("self.sp2_wan2 = %s " % self.sp2_wan2)
        self.sp2lan0, self.sp2lan0_zero = self.sp2.SPNetwork(self.tb_params['ecvb-lan0-ip'])
        self.sp2lan1, self.sp2lan1_zero = self.sp2.SPNetwork(self.tb_params['ecvb-lan1-ip'])
        self.sp2lan2, self.sp2lan2_zero = self.sp2.SPNetwork(self.tb_params['ecvb-lan2-ip'])
        self.sp2wan0, self.sp2wan0_zero = self.sp1.SPNetwork(self.tb_params['ecvb-wan0-ip'])
        self.sp2wan1, self.sp2wan1_zero = self.sp1.SPNetwork(self.tb_params['ecvb-wan1-ip'])
        self.sp2wan2, self.sp2wan2_zero = self.sp1.SPNetwork(self.tb_params['ecvb-wan2-ip'])
        self.sp2routerid = self.sp2lan0 + '.100'
        self.sp2Lan0_with_zero = self.sp2lan0_zero + '/24'
        self.sp2Lan1_with_zero = self.sp2lan1_zero + '/24'
        self.sp2Lan2_with_zero = self.sp2lan2_zero + '/24'
        self.sp2Wan0_with_zero = self.sp2wan0_zero + '/24'
        self.sp2Wan1_with_zero = self.sp2wan1_zero + '/24'
        self.sp2Wan2_with_zero = self.sp2wan2_zero + '/24'

        self.wanem1_eth1 = self.tb_params['wanem1-eth1']
        self.step.genInfo("self.wanem1_eth1= %s " % self.wanem1_eth1)
        self.wanem1_eth2 = self.tb_params['wanem1-eth2']
        self.step.genInfo("self.wanem1_eth2= %s " % self.wanem1_eth2)
        self.wanem2_eth1 = self.tb_params['wanem2-eth1']
        self.step.genInfo("self.wanem2_eth1= %s " % self.wanem2_eth1)
        self.wanem2_eth2 = self.tb_params['wanem2-eth2']
        self.step.genInfo("self.wanem2_eth2= %s " % self.wanem2_eth2)
        self.wanem3_eth1 = self.tb_params['wanem3-eth1']
        self.step.genInfo("self.wanem3_eth1= %s " % self.wanem3_eth1)
        self.wanem3_eth2 = self.tb_params['wanem3-eth2']
        self.step.genInfo("self.wanem3_eth2= %s " % self.wanem3_eth2)
        self.wanem2Eth1, self.wanem2Eth1_zero = self.sp1.SPNetwork(self.tb_params['wanem2-eth1'])
        self.wanem2Eth1_with_zero = self.wanem2Eth1_zero + '/24'

        self.vra1_g2 = self.tb_params['VR1-g2']
        self.step.genInfo("self.vra1_g2 = %s " % self.vra1_g2)
        self.vra1_g3 = self.tb_params['VR1-g3']
        self.step.genInfo("self.vra1_g3 = %s " % self.vra1_g3)
        self.vra1g2, self.vra1g2_zero = self.sp1.SPNetwork(self.tb_params['VR1-g2'])
        self.vra1g2_with_zero = self.vra1g2_zero + '/24'
        self.vra1g3, self.vra1g3_zero = self.sp1.SPNetwork(self.tb_params['VR1-g3'])
        self.vra1g3_with_zero = self.vra1g3_zero + '/24'
        self.step.genInfo("self.vra1g2: %s, self.vra1g2_zero: %s, self.vra1g2_with_zero: %s" % (
        self.vra1g2, self.vra1g2_zero, self.vra1g2_with_zero))
        self.step.genInfo("self.vra1g3: %s, self.vra1g3_zero: %s, self.vra1g3_with_zero: %s" % (
        self.vra1g3, self.vra1g3_zero, self.vra1g3_with_zero))
        self.vra1routerid = self.vra1g2 + '.100'

        self.vra2_g2 = self.tb_params['VR2-g2']
        self.step.genInfo("self.vra2_g2 = %s " % self.vra2_g2)
        self.vra2_g3 = self.tb_params['VR2-g3']
        self.step.genInfo("self.vra2_g3 = %s " % self.vra2_g3)
        self.vra2_g4 = self.tb_params['VR2-g4']
        self.step.genInfo("self.vra2_g4 = %s " % self.vra2_g4)
        self.vra2g2, self.vra2g2_zero = self.sp1.SPNetwork(self.tb_params['VR2-g2'])
        self.vra2g2_with_zero = self.vra2g2_zero + '/24'
        self.vra2g3, self.vra2g3_zero = self.sp1.SPNetwork(self.tb_params['VR2-g3'])
        self.vra2g3_with_zero = self.vra2g3_zero + '/24'
        self.vra2g4, self.vra2g4_zero = self.sp1.SPNetwork(self.tb_params['VR2-g4'])
        self.vra2g4_with_zero = self.vra2g4_zero + '/24'
        self.step.genInfo("self.vra2g2: %s, self.vra2g2_zero: %s, self.vra2g2_with_zero: %s" % (
        self.vra2g2, self.vra2g2_zero, self.vra2g2_with_zero))
        self.step.genInfo("self.vra2g3: %s, self.vra2g3_zero: %s, self.vra2g3_with_zero: %s" % (
        self.vra2g3, self.vra2g3_zero, self.vra2g3_with_zero))
        self.step.genInfo("self.vra2g4: %s, self.vra2g4_zero: %s, self.vra2g4_with_zero: %s" % (
        self.vra2g4, self.vra2g4_zero, self.vra2g4_with_zero))
        self.vra2routerid = self.vra2g3 + '.100'

        self.vra3_g2 = self.tb_params['VR3-g2']
        self.step.genInfo("self.vra3_g2 = %s " % self.vra3_g2)
        self.vra3_g3 = self.tb_params['VR3-g3']
        self.step.genInfo("self.vra3_g3 = %s " % self.vra3_g3)
        self.vra3g2, self.vra3g2_zero = self.sp1.SPNetwork(self.tb_params['VR3-g2'])
        self.vra3g2_with_zero = self.vra3g2_zero + '/24'
        self.vra3g3, self.vra3g3_zero = self.sp1.SPNetwork(self.tb_params['VR3-g3'])
        self.vra3g3_with_zero = self.vra3g3_zero + '/24'
        self.step.genInfo("self.vra3g2: %s, self.vra3g2_zero: %s, self.vra3g2_with_zero: %s" % (
        self.vra3g2, self.vra3g2_zero, self.vra3g2_with_zero))
        self.step.genInfo("self.vra3g3: %s, self.vra3g3_zero: %s, self.vra3g3_with_zero: %s" % (
        self.vra3g3, self.vra3g3_zero, self.vra3g3_with_zero))
        self.vra3routerid = self.vra3g2 + '.100'

        self.vra4_g2 = self.tb_params['VR4-g2']
        self.step.genInfo("self.vra4_g2 = %s " % self.vra4_g2)
        self.vra4_g3 = self.tb_params['VR4-g3']
        self.step.genInfo("self.vra4_g3 = %s " % self.vra4_g3)
        self.vra4g2, self.vra4g2_zero = self.sp1.SPNetwork(self.tb_params['VR4-g2'])
        self.vra4g2_with_zero = self.vra4g2_zero + '/24'
        self.vra4g3, self.vra4g3_zero = self.sp1.SPNetwork(self.tb_params['VR4-g3'])
        self.vra4g3_with_zero = self.vra4g3_zero + '/24'
        self.step.genInfo("self.vra4g2: %s, self.vra4g2_zero: %s, self.vra4g2_with_zero: %s" % (
        self.vra4g2, self.vra4g2_zero, self.vra4g2_with_zero))
        self.step.genInfo("self.vra4g3: %s, self.vra4g3_zero: %s, self.vra4g3_with_zero: %s" % (
        self.vra4g3, self.vra4g3_zero, self.vra4g3_with_zero))
        self.vra4routerid = self.vra4g2 + '.100'

        self.vra5_g2 = self.tb_params['VR5-g2']
        self.step.genInfo("self.vra5_g2 = %s " % self.vra5_g2)
        self.vra5_g3 = self.tb_params['VR5-g3']
        self.step.genInfo("self.vra5_g3 = %s " % self.vra5_g3)
        self.vra5g2, self.vra5g2_zero = self.sp1.SPNetwork(self.tb_params['VR5-g2'])
        self.vra5g2_with_zero = self.vra5g2_zero + '/24'
        self.vra5g3, self.vra5g3_zero = self.sp1.SPNetwork(self.tb_params['VR5-g3'])
        self.vra5g3_with_zero = self.vra5g3_zero + '/24'
        self.step.genInfo("self.vra5g2: %s, self.vra5g2_zero: %s, self.vra5g2_with_zero: %s" % (
        self.vra5g2, self.vra5g2_zero, self.vra5g2_with_zero))
        self.step.genInfo("self.vra5g3: %s, self.vra5g3_zero: %s, self.vra5g3_with_zero: %s" % (
        self.vra5g3, self.vra5g3_zero, self.vra5g3_with_zero))
        self.vra5routerid = self.vra5g2 + '.100'

        self.vra6_g2 = self.tb_params['VR6-g2']
        self.step.genInfo("self.vra6_g2 = %s " % self.vra6_g2)
        self.vra6_g3 = self.tb_params['VR6-g3']
        self.step.genInfo("self.vra6_g3 = %s " % self.vra6_g3)
        self.vra6_g4 = self.tb_params['VR6-g4']
        self.step.genInfo("self.vra6_g4 = %s " % self.vra6_g4)
        self.vra6_g5 = self.tb_params['VR6-g5']
        self.step.genInfo("self.vra6_g5 = %s " % self.vra6_g5)
        self.vra6g2, self.vra6g2_zero = self.sp1.SPNetwork(self.tb_params['VR6-g2'])
        self.vra6g2_with_zero = self.vra6g2_zero + '/24'
        self.vra6g3, self.vra6g3_zero = self.sp1.SPNetwork(self.tb_params['VR6-g3'])
        self.vra6g3_with_zero = self.vra6g3_zero + '/24'
        self.vra6g4, self.vra6g4_zero = self.sp1.SPNetwork(self.tb_params['VR6-g4'])
        self.vra6g4_with_zero = self.vra6g4_zero + '/24'
        self.vra6g5, self.vra6g5_zero = self.sp1.SPNetwork(self.tb_params['VR6-g5'])
        self.vra6g5_with_zero = self.vra6g5_zero + '/24'
        self.step.genInfo("self.vra6g2: %s, self.vra6g2_zero: %s, self.vra6g2_with_zero: %s" % (
        self.vra6g2, self.vra6g2_zero, self.vra6g2_with_zero))
        self.step.genInfo("self.vra6g3: %s, self.vra6g3_zero: %s, self.vra6g3_with_zero: %s" % (
        self.vra6g3, self.vra6g3_zero, self.vra6g3_with_zero))
        self.step.genInfo("self.vra6g4: %s, self.vra6g4_zero: %s, self.vra6g4_with_zero: %s" % (
        self.vra6g4, self.vra6g4_zero, self.vra6g4_with_zero))
        self.step.genInfo("self.vra6g5: %s, self.vra6g5_zero: %s, self.vra6g5_with_zero: %s" % (
        self.vra6g5, self.vra6g5_zero, self.vra6g5_with_zero))
        self.vra6routerid = self.vra6g3 + '.100'

        self.vra7_g2 = self.tb_params['VR7-g2']
        self.step.genInfo("self.vra7_g2 = %s " % self.vra7_g2)
        self.vra7_g3 = self.tb_params['VR7-g3']
        self.step.genInfo("self.vra7_g3 = %s " % self.vra7_g3)
        self.vra7_g4 = self.tb_params['VR7-g4']
        self.step.genInfo("self.vra7_g4 = %s " % self.vra7_g4)
        self.vra7g2, self.vra7g2_zero = self.sp1.SPNetwork(self.tb_params['VR7-g2'])
        self.vra7g2_with_zero = self.vra7g2_zero + '/24'
        self.vra7g3, self.vra7g3_zero = self.sp1.SPNetwork(self.tb_params['VR7-g3'])
        self.vra7g3_with_zero = self.vra7g3_zero + '/24'
        self.step.genInfo("self.vra7g2: %s, self.vra7g2_zero: %s, self.vra7g2_with_zero: %s" % (
        self.vra7g2, self.vra7g2_zero, self.vra7g2_with_zero))
        self.step.genInfo("self.vra7g3: %s, self.vra7g3_zero: %s, self.vra7g3_with_zero: %s" % (
        self.vra7g3, self.vra7g3_zero, self.vra7g3_with_zero))
        self.vra7routerid = self.vra7g3 + '.100'

        self.vra8_g2 = self.tb_params['VR8-g2']
        self.step.genInfo("self.vra8_g2 = %s " % self.vra8_g2)
        self.vra8_g3 = self.tb_params['VR8-g3']
        self.step.genInfo("self.vra8_g3 = %s " % self.vra8_g3)
        self.vra8_g4 = self.tb_params['VR8-g4']
        self.step.genInfo("self.vra8_g4 = %s " % self.vra8_g4)
        self.vra8_g5 = self.tb_params['VR8-g5']
        self.step.genInfo("self.vra8_g5 = %s " % self.vra8_g5)
        self.vra8g2, self.vra8g2_zero = self.sp1.SPNetwork(self.tb_params['VR8-g2'])
        self.vra8g2_with_zero = self.vra8g2_zero + '/24'
        self.vra8g3, self.vra8g3_zero = self.sp1.SPNetwork(self.tb_params['VR8-g3'])
        self.vra8g3_with_zero = self.vra8g3_zero + '/24'
        self.vra8g4, self.vra8g4_zero = self.sp1.SPNetwork(self.tb_params['VR8-g4'])
        self.vra8g4_with_zero = self.vra8g4_zero + '/24'
        self.vra8g5, self.vra8g5_zero = self.sp1.SPNetwork(self.tb_params['VR8-g5'])
        self.vra8g5_with_zero = self.vra8g5_zero + '/24'
        self.step.genInfo("self.vra8g2: %s, self.vra8g2_zero: %s, self.vra8g2_with_zero: %s" % (
        self.vra8g2, self.vra8g2_zero, self.vra8g2_with_zero))
        self.step.genInfo("self.vra8g3: %s, self.vra8g3_zero: %s, self.vra8g3_with_zero: %s" % (
        self.vra8g3, self.vra8g3_zero, self.vra8g3_with_zero))
        self.step.genInfo("self.vra8g4: %s, self.vra8g4_zero: %s, self.vra8g4_with_zero: %s" % (
        self.vra8g4, self.vra8g4_zero, self.vra8g4_with_zero))
        self.step.genInfo("self.vra8g5: %s, self.vra8g5_zero: %s, self.vra8g5_with_zero: %s" % (
        self.vra8g5, self.vra8g5_zero, self.vra8g5_with_zero))
        self.vra8routerid = self.vra8g3 + '.100'

        self.vrb9_g2 = self.tb_params['VR9-g2']
        self.step.genInfo("self.vrb9_g2 = %s " % self.vrb9_g2)
        self.vrb9_g3 = self.tb_params['VR9-g3']
        self.step.genInfo("self.vrb9_g3 = %s " % self.vrb9_g3)
        self.vrb9g2, self.vrb9g2_zero = self.sp1.SPNetwork(self.tb_params['VR9-g2'])
        self.vrb9g2_with_zero = self.vrb9g2_zero + '/24'
        self.vrb9g3, self.vrb9g3_zero = self.sp1.SPNetwork(self.tb_params['VR9-g3'])
        self.vrb9g3_with_zero = self.vrb9g3_zero + '/24'
        self.step.genInfo("self.vrb9g2: %s, self.vrb9g2_zero: %s, self.vrb9g2_with_zero: %s" % (
        self.vrb9g2, self.vrb9g2_zero, self.vrb9g2_with_zero))
        self.step.genInfo("self.vrb9g3: %s, self.vrb9g3_zero: %s, self.vrb9g3_with_zero: %s" % (
        self.vrb9g3, self.vrb9g3_zero, self.vrb9g3_with_zero))
        self.vrb9routerid = self.vrb9g2 + '.100'

        self.vrb10_g2 = self.tb_params['VR10-g2']
        self.step.genInfo("self.vrb10_g2 = %s " % self.vrb10_g2)
        self.vrb10_g3 = self.tb_params['VR10-g3']
        self.step.genInfo("self.vrb10_g3 = %s " % self.vrb10_g3)
        self.vrb10g2, self.vrb10g2_zero = self.sp1.SPNetwork(self.tb_params['VR10-g2'])
        self.vrb10g2_with_zero = self.vrb10g2_zero + '/24'
        self.vrb10g3, self.vrb10g3_zero = self.sp1.SPNetwork(self.tb_params['VR10-g3'])
        self.vrb10g3_with_zero = self.vrb10g3_zero + '/24'
        self.step.genInfo("self.vrb10g2: %s, self.vrb10g2_zero: %s, self.vrb10g2_with_zero: %s" % (
        self.vrb10g2, self.vrb10g2_zero, self.vrb10g2_with_zero))
        self.step.genInfo("self.vrb10g3: %s, self.vrb10g3_zero: %s, self.vrb10g3_with_zero: %s" % (
        self.vrb10g3, self.vrb10g3_zero, self.vrb10g3_with_zero))
        self.vrb10routerid = self.vrb10g2 + '.100'

        self.vrb11_g2 = self.tb_params['VR11-g2']
        self.step.genInfo("self.vrb11_g2 = %s " % self.vrb11_g2)
        self.vrb11_g3 = self.tb_params['VR11-g3']
        self.step.genInfo("self.vrb11_g3 = %s " % self.vrb11_g3)
        self.vrb11g2, self.vrb11g2_zero = self.sp1.SPNetwork(self.tb_params['VR11-g2'])
        self.vrb11g2_with_zero = self.vrb11g2_zero + '/24'
        self.vrb11g3, self.vrb11g3_zero = self.sp1.SPNetwork(self.tb_params['VR11-g3'])
        self.vrb11g3_with_zero = self.vrb11g3_zero + '/24'
        self.step.genInfo("self.vrb11g2: %s, self.vrb11g2_zero: %s, self.vrb11g2_with_zero: %s" % (
        self.vrb11g2, self.vrb11g2_zero, self.vrb11g2_with_zero))
        self.step.genInfo("self.vrb11g3: %s, self.vrb11g3_zero: %s, self.vrb11g3_with_zero: %s" % (
        self.vrb11g3, self.vrb11g3_zero, self.vrb11g3_with_zero))
        self.vrb11routerid = self.vrb11g2 + '.100'

        self.vrb12_g2 = self.tb_params['VR12-g2']
        self.step.genInfo("self.vrb12_g2 = %s " % self.vrb12_g2)
        self.vrb12_g3 = self.tb_params['VR12-g3']
        self.step.genInfo("self.vrb12_g3 = %s " % self.vrb12_g3)
        self.vrb12g2, self.vrb12g2_zero = self.sp1.SPNetwork(self.tb_params['VR12-g2'])
        self.vrb12g2_with_zero = self.vrb12g2_zero + '/24'
        self.vrb12g3, self.vrb12g3_zero = self.sp1.SPNetwork(self.tb_params['VR12-g3'])
        self.vrb12g3_with_zero = self.vrb12g3_zero + '/24'
        self.step.genInfo("self.vrb12g2: %s, self.vrb12g2_zero: %s, self.vrb12g2_with_zero: %s" % (
        self.vrb12g2, self.vrb12g2_zero, self.vrb12g2_with_zero))
        self.step.genInfo("self.vrb12g3: %s, self.vrb12g3_zero: %s, self.vrb12g3_with_zero: %s" % (
        self.vrb12g3, self.vrb12g3_zero, self.vrb12g3_with_zero))
        self.vrb12routerid = self.vrb12g2 + '.100'

        self.vrb13_g2 = self.tb_params['VR13-g2']
        self.step.genInfo("self.vrb13_g2 = %s " % self.vrb13_g2)
        self.vrb13_g3 = self.tb_params['VR13-g3']
        self.step.genInfo("self.vrb13_g3 = %s " % self.vrb13_g3)
        self.vrb13g2, self.vrb13g2_zero = self.sp1.SPNetwork(self.tb_params['VR13-g2'])
        self.vrb13g2_with_zero = self.vrb13g2_zero + '/24'
        self.vrb13g3, self.vrb13g3_zero = self.sp1.SPNetwork(self.tb_params['VR13-g3'])
        self.vrb13g3_with_zero = self.vrb13g3_zero + '/24'
        self.step.genInfo("self.vrb13g2: %s, self.vrb13g2_zero: %s, self.vrb13g2_with_zero: %s" % (
        self.vrb13g2, self.vrb13g2_zero, self.vrb13g2_with_zero))
        self.step.genInfo("self.vrb13g3: %s, self.vrb13g3_zero: %s, self.vrb13g3_with_zero: %s" % (
        self.vrb13g3, self.vrb13g3_zero, self.vrb13g3_with_zero))
        self.vrb13routerid = self.vrb13g2 + '.100'

        self.vrb14_g2 = self.tb_params['VR14-g2']
        self.step.genInfo("self.vrb14_g2 = %s " % self.vrb14_g2)
        self.vrb14_g3 = self.tb_params['VR14-g3']
        self.step.genInfo("self.vrb14_g3 = %s " % self.vrb14_g3)
        self.vrb14g2, self.vrb14g2_zero = self.sp1.SPNetwork(self.tb_params['VR14-g2'])
        self.vrb14g2_with_zero = self.vrb14g2_zero + '/24'
        self.vrb14g3, self.vrb14g3_zero = self.sp1.SPNetwork(self.tb_params['VR14-g3'])
        self.vrb14g3_with_zero = self.vrb14g3_zero + '/24'
        self.step.genInfo("self.vrb14g2: %s, self.vrb14g2_zero: %s, self.vrb14g2_with_zero: %s" % (
        self.vrb14g2, self.vrb14g2_zero, self.vrb14g2_with_zero))
        self.step.genInfo("self.vrb14g3: %s, self.vrb14g3_zero: %s, self.vrb14g3_with_zero: %s" % (
        self.vrb14g3, self.vrb14g3_zero, self.vrb14g3_with_zero))
        self.vrb14routerid = self.vrb14g2 + '.100'

        self.vrb15_g2 = self.tb_params['VR15-g2']
        self.step.genInfo("self.vrb15_g2 = %s " % self.vrb15_g2)
        self.vrb15_g3 = self.tb_params['VR15-g3']
        self.step.genInfo("self.vrb15_g3 = %s " % self.vrb15_g3)
        self.vrb15g2, self.vrb15g2_zero = self.sp1.SPNetwork(self.tb_params['VR15-g2'])
        self.vrb15g2_with_zero = self.vrb15g2_zero + '/24'
        self.vrb15g3, self.vrb15g3_zero = self.sp1.SPNetwork(self.tb_params['VR15-g3'])
        self.vrb15g3_with_zero = self.vrb15g3_zero + '/24'
        self.vrb15_g4 = self.tb_params['VR15-g4']
        self.step.genInfo("self.vrb15_g4 = %s " % self.vrb15_g4)
        self.vrb15g4, self.vrb15g4_zero = self.sp1.SPNetwork(self.tb_params['VR15-g4'])
        self.vrb15g4_with_zero = self.vrb15g4_zero + '/24'
        self.step.genInfo("self.vrb15g2: %s, self.vrb15g2_zero: %s, self.vrb15g2_with_zero: %s" % (
        self.vrb15g2, self.vrb15g2_zero, self.vrb15g2_with_zero))
        self.step.genInfo("self.vrb15g3: %s, self.vrb15g3_zero: %s, self.vrb15g3_with_zero: %s" % (
        self.vrb15g3, self.vrb15g3_zero, self.vrb15g3_with_zero))
        self.step.genInfo("self.vrb15g4: %s, self.vrb15g4_zero: %s, self.vrb15g4_with_zero: %s" % (
        self.vrb15g4, self.vrb15g4_zero, self.vrb15g4_with_zero))
        self.vrb15routerid = self.vrb15g2 + '.100'

        self.vrc16_g2 = self.tb_params['VR16-g2']
        self.step.genInfo("self.vrc16_g2 = %s " % self.vrc16_g2)
        self.vrc16_g3 = self.tb_params['VR16-g3']
        self.step.genInfo("self.vrc16_g3 = %s " % self.vrc16_g3)
        self.vrc16g2, self.vrc16g2_zero = self.sp1.SPNetwork(self.tb_params['VR16-g2'])
        self.vrc16g2_with_zero = self.vrc16g2_zero + '/24'
        self.vrc16g3, self.vrc16g3_zero = self.sp1.SPNetwork(self.tb_params['VR16-g3'])
        self.vrc16g3_with_zero = self.vrc16g3_zero + '/24'
        self.step.genInfo("self.vrc16g2: %s, self.vrc16g2_zero: %s, self.vrc16g2_with_zero: %s" % (
        self.vrc16g2, self.vrc16g2_zero, self.vrc16g2_with_zero))
        self.step.genInfo("self.vrc16g3: %s, self.vrc16g3_zero: %s, self.vrc16g3_with_zero: %s" % (
        self.vrc16g3, self.vrc16g3_zero, self.vrc16g3_with_zero))
        self.vrc16routerid = self.vrc16g2 + '.100'

        self.tga1_eth1 = self.tb_params['tga1-eth1']
        self.step.genInfo("self.tga1_eth1 = %s " % self.tga1_eth1)
        self.tga1Eth1, self.tga1_eth1_zero = self.sp1.SPNetwork(self.tga1_eth1)
        self.tga1Eth1_with_zero = self.tga1_eth1_zero + '/24'
        self.step.genInfo("self.tga1Eth1: %s, self.tga1_eth1_zero: %s, self.tga1Eth1_with_zero: %s" % (
        self.tga1Eth1, self.tga1_eth1_zero, self.tga1Eth1_with_zero))

        self.tga2_eth1 = self.tb_params['tga2-eth1']
        self.step.genInfo("self.tga2_eth1 = %s " % self.tga2_eth1)
        self.tga2Eth1, self.tga2_eth1_zero = self.sp1.SPNetwork(self.tga2_eth1)
        self.tga2Eth1_with_zero = self.tga2_eth1_zero + '/24'
        self.step.genInfo("self.tga2Eth1: %s, self.tga2_eth1_zero: %s, self.tga2Eth1_with_zero: %s" % (
        self.tga2Eth1, self.tga2_eth1_zero, self.tga2Eth1_with_zero))

        self.tga3_eth1 = self.tb_params['tga3-eth1']
        self.step.genInfo("self.tga3_eth1 = %s " % self.tga3_eth1)
        self.tga3Eth1, self.tga3_eth1_zero = self.sp1.SPNetwork(self.tga3_eth1)
        self.tga3Eth1_with_zero = self.tga3_eth1_zero + '/24'
        self.step.genInfo("self.tga3Eth1: %s, self.tga3_eth1_zero: %s, self.tga3Eth1_with_zero: %s" % (
        self.tga3Eth1, self.tga3_eth1_zero, self.tga3Eth1_with_zero))

        self.tga4_eth1 = self.tb_params['tga4-eth1']
        self.step.genInfo("self.tga4_eth1 = %s " % self.tga4_eth1)
        self.tga4Eth1, self.tga4_eth1_zero = self.sp1.SPNetwork(self.tga4_eth1)
        self.tga4Eth1_with_zero = self.tga4_eth1_zero + '/24'
        self.step.genInfo("self.tga4Eth1: %s, self.tga4_eth1_zero: %s, self.tga4Eth1_with_zero: %s" % (
        self.tga4Eth1, self.tga4_eth1_zero, self.tga4Eth1_with_zero))

        self.tga5_eth1 = self.tb_params['tga5-eth1']
        self.step.genInfo("self.tga5_eth1 = %s " % self.tga5_eth1)
        self.tga5Eth1, self.tga5_eth1_zero = self.sp1.SPNetwork(self.tga5_eth1)
        self.tga5Eth1_with_zero = self.tga5_eth1_zero + '/24'
        self.step.genInfo("self.tga5Eth1: %s, self.tga5_eth1_zero: %s, self.tga5Eth1_with_zero: %s" % (
        self.tga5Eth1, self.tga5_eth1_zero, self.tga5Eth1_with_zero))

        self.tgb1_eth1 = self.tb_params['tgb1-eth1']
        self.step.genInfo("self.tgb1_eth1 = %s " % self.tgb1_eth1)
        self.tgb1Eth1, self.tgb1_eth1_zero = self.sp1.SPNetwork(self.tgb1_eth1)
        self.tgb1Eth1_with_zero = self.tgb1_eth1_zero + '/24'
        self.step.genInfo("self.tgb1Eth1: %s, self.tgb1_eth1_zero: %s, self.tgb1Eth1_with_zero: %s" % (
        self.tgb1Eth1, self.tgb1_eth1_zero, self.tgb1Eth1_with_zero))

        self.tgb2_eth1 = self.tb_params['tgb2-eth1']
        self.step.genInfo("self.tgb2_eth1 = %s " % self.tgb2_eth1)
        self.tgb2Eth1, self.tgb2_eth1_zero = self.sp1.SPNetwork(self.tgb2_eth1)
        self.tgb2Eth1_with_zero = self.tgb2_eth1_zero + '/24'
        self.step.genInfo("self.tgb2Eth1: %s, self.tgb2_eth1_zero: %s, self.tgb2Eth1_with_zero: %s" % (
        self.tgb2Eth1, self.tgb2_eth1_zero, self.tgb2Eth1_with_zero))

        self.tgb3_eth1 = self.tb_params['tgb3-eth1']
        self.step.genInfo("self.tgb3_eth1 = %s " % self.tgb3_eth1)
        self.tgb3Eth1, self.tgb3_eth1_zero = self.sp1.SPNetwork(self.tgb3_eth1)
        self.tgb3Eth1_with_zero = self.tgb3_eth1_zero + '/24'
        self.step.genInfo("self.tgb3Eth1: %s, self.tgb3_eth1_zero: %s, self.tgb3Eth1_with_zero: %s" % (
        self.tgb3Eth1, self.tgb3_eth1_zero, self.tgb3Eth1_with_zero))

        self.tgc1_eth1 = self.tb_params['tgc1-eth1']
        self.step.genInfo("self.tgc1_eth1 = %s " % self.tgc1_eth1)
        self.tgc1Eth1, self.tgc1_eth1_zero = self.sp1.SPNetwork(self.tgc1_eth1)
        self.tgc1Eth1_with_zero = self.tgc1_eth1_zero + '/24'
        self.step.genInfo("self.tgc1Eth1: %s, self.tgc1_eth1_zero: %s, self.tgc1Eth1_with_zero: %s" % (
        self.tgc1Eth1, self.tgc1_eth1_zero, self.tgc1Eth1_with_zero))

        self.static1 = (lab_credentials.get('ip_0013'))
        self.static1_32 = self.static1 + '/32'
        self.static2 = (lab_credentials.get('ip_0017'))
        self.static2_32 = self.static2 + '/32'
        self.static3 = (lab_credentials.get('ip_0023'))
        self.static3_32 = self.static3 + '/32'

        # self.vr_names = ["VR1", "VR2", "VR3", "VR4", "VR5", "VR8", "VR9", "VR13", "VR14", "VR15"]
        # self.vr_names = ["VR10", "VR11", "VR15"]
        # if len(self.vr_names) >0:
        #    self.vrs = createSpecificVRInfo(self.vr_names)     

        self.spip1 = self.sps[0]["mgmt_addr"]
        self.spip2 = self.sps[1]["mgmt_addr"]
        self.appName = "bgpreg-ecva"

        self.vxoa_version = getApplianceVersion(self.spsessions[0], "full")

        self.version821 = compareApplianceVersion(self.spsessions[0], "8.2.1")  # self.vxoa_version.startswith('8.2.1')

        if self.version821:
            self.step.genStep(" Config SP redistribute ospf,bgp routes to peer.")
            self.sp1.createRoutemapSub(self.sps[0], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.sp2.createRoutemapSub(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out",
                                       action="permit")
            self.spsessions[0].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
            self.spsessions[1].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])

        self.init()

    def BuildOverlay(self):
        self.__buildOverlay()

    def NextHopSelf_VR5_ebgp_VR6_ibgp(self):
        self.step.genStep(" Login VR5, VR6")
        self.vr_names = ["VR5", "VR6"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr5 = OSPF_VR_lib()
        self.vr6 = OSPF_VR_lib()

        v1 = self.vrs[0]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[0]['vr_sess'].execute("terminal length 0", timeout=180)
        v1 = self.vrs[1]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[1]['vr_sess'].execute("terminal length 0", timeout=180)

        self.step.genInfo(" Clean up VR5 config if there is bgp or ospf config. ")
        out1 = self.vrs[0]['vr_sess'].execute("show run", timeout=180)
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

        self.step.genInfo(" Clean up VR6 config if there is bgp or ospf config. ")
        out1 = self.vrs[1]['vr_sess'].execute("show run", timeout=180)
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

    def NextHopSelf_VR5_ebgp_VR15_ibgp(self):
        self.step.genStep(" Login VR5, VR15")
        self.vr_names = ["VR5", "VR15"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr5 = OSPF_VR_lib()
        self.vr15 = OSPF_VR_lib()

        v1 = self.vrs[0]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[0]['vr_sess'].execute("terminal length 0", timeout=180)
        v1 = self.vrs[1]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[1]['vr_sess'].execute("terminal length 0", timeout=180)

        self.step.genInfo(" Clean up VR5 config if there is bgp or ospf config. ")
        out1 = self.vrs[0]['vr_sess'].execute("show run", timeout=180)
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

        self.step.genInfo(" Clean up VR6 config if there is bgp or ospf config. ")
        out1 = self.vrs[1]['vr_sess'].execute("show run", timeout=180)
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

    def NextHopSelf_VR5_ebgp_VR15_VR8_ebgp(self):
        self.step.genStep(" Login VR5, VR15, VR8")
        self.vr_names = ["VR5", "VR15", "VR8"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr5 = OSPF_VR_lib()
        self.vr15 = OSPF_VR_lib()
        self.vr8 = OSPF_VR_lib()

        v1 = self.vrs[0]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[0]['vr_sess'].execute("terminal length 0", timeout=180)
        v1 = self.vrs[1]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[1]['vr_sess'].execute("terminal length 0", timeout=180)
        v1 = self.vrs[2]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[2]['vr_sess'].execute("terminal length 0", timeout=180)

        self.step.genInfo(" Clean up VR5 config if there is bgp or ospf config. ")
        out1 = self.vrs[0]['vr_sess'].execute("show run", timeout=180)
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

        self.step.genInfo(" Clean up VR15 config if there is bgp or ospf config. ")
        out1 = self.vrs[1]['vr_sess'].execute("show run", timeout=180)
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

        self.step.genInfo(" Clean up VR8 config if there is bgp or ospf config. ")
        out1 = self.vrs[2]['vr_sess'].execute("show run", timeout=180)
        self.vrs[2]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[2]['vr_sess'].execute(v1, timeout=180)
        m2 = re.search(r'router ospf \d+', out1)
        if m2 != None:
            self.step.genInfo("Match OSPF")
            self.step.genInfo(m2.group())
            v2 = 'no ' + m2.group()
            self.step.genInfo(v2)
            self.vrs[2]['vr_sess'].execute(v2, timeout=180)

    def original_AD_values(self):
        self.ospfc = ['system admin-distance subnet-shared 10']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ebgp 25']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ibgp 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance local 1']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ospf 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance remote-bgp 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance remote-ospf 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system auto-subnet bgp-redistribute disable', 'system auto-subnet ospf-redistribute disable',
                      'no ospf redistribute bgp', 'no bgp redistribute ospf']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['system admin-distance subnet-shared 10']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ebgp 25']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ibgp 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance local 1']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance ospf 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance remote-bgp 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system admin-distance remote-ospf 20']
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc1 = ['system auto-subnet bgp-redistribute disable', 'system auto-subnet ospf-redistribute disable',
                       'no ospf redistribute bgp', 'no bgp redistribute ospf']
        self.sp2.config_SP_OSPF(self.ospfc1)

    def AS_cleanup_SP2_bgp_config(self):
        self.out1 = self.spsessions[1].execute('bgp enable')
        self.out1 = self.spsessions[1].execute('bgp asn 100')
        self.out1 = self.spsessions[1].execute('no bgp graceful-restart enable')
        self.out1 = self.spsessions[1].execute(('no bgp neighbor ' + lab_credentials.get('ip_1394')))
        self.out1 = self.spsessions[1].execute(('no bgp router-id ' + lab_credentials.get('ip_1393')))
        self.out1 = self.spsessions[1].execute('no bgp asn 100')
        self.out1 = self.spsessions[1].execute('bgp disable')
        time.sleep(10)
        self.out1 = self.spsessions[1].execute('bgp enable')
        self.out1 = self.spsessions[1].execute('bgp asn 200')
        self.out1 = self.spsessions[1].execute('no bgp neighbor %s' % self.vrb15_g2)
        self.out1 = self.spsessions[1].execute('write mem')

    def config_VR6_SP1Lan2_ibgp(self):
        self.vr6cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra6routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_lan2, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)
        if self.version821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 120' % self.vra6_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vra6_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vra6_g2,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 120 branch' % self.vra6_g2, 'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP1 Lan2, VRA6 iBGP is established ")
        bgpup = self.sp1.ChkBGPState(self.vra6_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Lan2 ibgp with VRA6 is UP.')
        else:
            self.step.genInfo('== SP1 Lan2 ibgp with VRA6 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR6_SP1Lan2_ebgp(self):
        self.vr6cli = ["config t", "router bgp 220", "bgp router-id %s" % self.vra6routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_lan2, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)
        if self.version821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 220' % self.vra6_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vra6_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vra6_g2,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 220 branch' % self.vra6_g2, 'bgp enable']

        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP1 Lan2, VRA6 iBGP is established ")
        bgpup = self.sp1.ChkBGPState(self.vra6_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Lan2 ibgp with VRA6 is UP.')
        else:
            self.step.genInfo('== SP1 Lan2 ibgp with VRA6 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR15_SP2Lan2_ibgp(self):
        self.vr6cli = ["config t", "router bgp 200", "bgp router-id %s" % self.vrb15routerid,
                       "neighbor %s remote-as 200" % self.sp2_lan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp2_lan2, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)
        if self.version821:
            #self.ospfc = ['bgp disable', 'ospf disable', 'bgp enable', 'bgp router-id %s' % self.sp2routerid,
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp2routerid,
                          'bgp asn 200', 'bgp neighbor %s remote-as 200' % self.vrb15_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vrb15_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vrb15_g2,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp enable', 'bgp router-id %s' % self.sp2routerid,
                          'bgp asn 200', 'bgp neighbor %s remote-as 200 branch' % self.vrb15_g2, 'bgp enable']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP2 Lan2, VRB15 iBGP is established ")
        bgpup = self.sp2.ChkBGPState(self.vrb15_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP2 Lan2 ibgp with VRB15 is UP.')
        else:
            self.step.genInfo('== SP2 Lan2 ibgp with VRB15 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR15_SP2Lan2_ebgp(self):
        self.vr6cli = ["config t", "router bgp 2000", "bgp router-id %s" % self.vrb15routerid,
                       "neighbor %s remote-as 200" % self.sp2_lan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp2_lan2, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)
        if self.version821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp enable', 'bgp router-id %s' % self.sp2routerid,
                          'bgp asn 2000', 'bgp neighbor %s remote-as 200' % self.vrb15_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vrb15_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vrb15_g2,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp enable', 'bgp router-id %s' % self.sp2routerid,
                          'bgp asn 2000', 'bgp neighbor %s remote-as 200 branch' % self.vrb15_g2, 'bgp enable']

        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP2 Lan2, VRB15 eBGP is established ")
        bgpup = self.sp2.ChkBGPState(self.vrb15_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP2 Lan2 ibgp with VRB15 is UP.')
        else:
            self.step.genInfo('== SP2 Lan2 ibgp with VRB15 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR15_SP2Lan2_ebgp_asn120(self):
        fail_flag = 0
        self.vr6cli = ["config t", "router bgp 2000", "bgp router-id %s" % self.vrb15routerid,
                       "neighbor %s remote-as 120" % self.sp2_lan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp2_lan2, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)
        if self.version821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp2routerid,
                          'bgp asn 120', 'bgp neighbor %s remote-as 2000' % self.vrb15_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vrb15_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vrb15_g2,
                          'bgp enable']

        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp enable', 'bgp router-id %s' % self.sp2routerid,
                          'bgp asn 120', 'bgp neighbor %s remote-as 2000 branch' % self.vrb15_g2, 'bgp enable']

        self.sp2.config_SP_OSPF(self.ospfc)

        try:
            self.step.genStep("Verify SP2 Lan2, VRB15 eBGP is established ")
            bgpup = self.sp2.ChkBGPState(self.vrb15_g2)
            if bgpup == 1:
                self.step.genInfo(' == SP2 Lan2 ibgp with VRB15 is UP.')
            else:
                self.step.genInfo('== SP2 Lan2 ibgp with VRB15 is NOT up. ==')
                assert_equal(bgpup, '1')
        except Exception as e:
            fail_flag += 1
            if fail_flag == 2:
                raise AssertionError("SP2 Lan2 ibgp with VRB15 is NOT up. Tried 2 times. ")
            self.step.genInfo(e)
            self.NextHopSelf_VR5_ebgp_VR15_VR8_ebgp()
            self.config_VR15_SP2Lan2_ebgp_asn120()

    def config_VR8_SP1Lan2_ebgp(self):
        self.vr6cli = ["config t", "router bgp 3000", "bgp router-id %s" % self.vra8routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_lan2, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)
        if self.version821:
            self.ospfc = ['bgp enable', 'bgp router-id %s' % self.sp2routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 3000' % self.vra8_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vra8_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vra8_g2,
                          'bgp enable']
        else:
            self.ospfc = ['bgp enable', 'bgp router-id %s' % self.sp2routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 3000 branch' % self.vra8_g2, 'bgp enable']

        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP1 Lan2, VRa8 eBGP is established ")
        bgpup = self.sp1.ChkBGPState(self.vra8_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Lan2 ebgp with VRa8 is UP.')
        else:
            self.step.genInfo('== SP1 Lan2 ebgp with VRa8 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR15_VR8_ebgp(self):
        self.vr6cli = ["config t", "router bgp 3000", "neighbor %s remote-as 2000" % self.vrb15_g4,
                       "neighbor %s soft-reconfiguration inbound" % self.vrb15_g4, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.vr6cli = ["config t", "router bgp 2000", "neighbor %s remote-as 3000" % self.vra8_g5,
                       "neighbor %s soft-reconfiguration inbound" % self.vra8_g5, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        count = 0
        while count < 20:
            time.sleep(5)
            vrb11out = self.vrs[1]['vr_sess'].execute("show ip bgp neighbor %s" % self.vra8_g5)
            bgpstatus = self.vrlib.ShowIpBgpNeighbor(vrb11out, self.vra8_g5)
            if bgpstatus == "yes":
                break
            else:
                count = count + 1
        if bgpstatus == "no":
            self.step.genInfo(" BGP neighbor %s is not established. " % self.vra8_g5)
            raise AssertionError(" BGP neighbor %s is not established. " % self.vra8_g5)

    def config_VR8_block1115_from_SP1(self):
        self.vr6cli = ["config t", ("ip prefix-list route1115 seq 5 deny " + lab_credentials.get('ip_0017') + "/32"), "route-map route1115 deny 10",
                       "match ip address prefix-list route1115", "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.vr7cli = ["config t", "router bgp 3000", "neighbor %s route-map route1115 in" % self.sp1_lan2, "exit",
                       "exit"]
        for x in self.vr7cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

    def config_VR6_SP1Lan2_VLAN_ibgp(self):
        self.step.genStep(" Config VR1 vlan 10 on gig 1. ")
        self.vrc1 = ['config t', 'interface gig 2', (('no ip address %s 255.255.255.0')) % self.vra6_g2, 'exit', 'exit']
        for x in self.vrc1:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        vrc1 = ['config t', 'int gig 2.10', 'encapsulation dot1Q 10', (('ip address %s 255.255.255.0')) % self.vra6_g2,
                'exit', 'exit']
        for x in vrc1:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.vr6cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra6routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_lan2, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.step.genStep(" Config vlan on VR6 g2 interface. ")
        self.ospfc = ['no system router rtr3', 'system router rtr3 create interface lan2 lan',
                      (('system router rtr3 ip %s /24 nexthop 0.0.0.0 vlan 10')) % self.sp1_lan2]
        self.sp1.config_SP_OSPF(self.ospfc)

        if self.version821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 120' % self.vra6_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vra6_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vra6_g2,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 120 branch' % self.vra6_g2, 'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP1 Lan2, VRA6 iBGP is established ")
        bgpup = self.sp1.ChkBGPState(self.vra6_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Lan2 ibgp with VRA6 is UP.')
        else:
            self.step.genInfo('== SP1 Lan2 ibgp with VRA6 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR5_SP1Wan2_ebgp_250(self):
        self.vr4cli = ["config t", "router bgp 250", "bgp router-id %s" % self.vra5routerid,
                       "neighbor %s remote-as 120" % self.sp1_wan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_wan2, "exit", "exit"]
        for x in self.vr4cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        if self.version821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 250' % self.vra5_g3,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vra5_g3,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vra5_g3,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp1routerid, 'bgp asn 120',
                          'bgp neighbor %s remote-as 250 branch' % self.vra5_g3, 'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP1 Wan2, VRA5 eBGP is established ")
        bgpup = self.sp1.ChkBGPState(self.vra5_g3)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Wan2 ebgp with VRA5 is UP.')
        else:
            self.step.genInfo('== SP1 Wan2 ebgp with VRA5 is NOT up. ==')
            assert_equal(bgpup, '1')

    def VR5_redistribute_to_SP_250(self):
        vrc1 = ['config t', (('ip route %s 255.255.255.255 %s')) % (self.static2, self.wanem3_eth1), 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'ip prefix-list aspath1 permit %s' % self.static2_32, 'route-map aspath1 permit 10',
                'match ip address prefix-list aspath1', 'set as-path prepend 1 2 3 4 5', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

            # vrc1=['config t', '', 'route-map aspath1 permit 10', 'match ip address prefix-list aspath1', 'exit', 'exit']
        # for x in vrc1:
        #    self.vrs[0]['vr_sess'].execute(x)   

        vrc1 = ['config t', 'router bgp 250', 'neighbor %s route-map aspath1 out' % self.sp1_wan2,
                'redistribute static', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

    def VR5_redistribute_to_SP_250_NoOtherAS(self):
        vrc1 = ['config t', (('ip route %s 255.255.255.255 %s')) % (self.static2, self.wanem3_eth1), 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'router bgp 250', 'redistribute static', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

    def VR5_redistribute_moreAndcommunity_to_SP_250(self):
        vrc1 = ['config t', (('ip route %s 255.255.255.255 %s')) % (self.static2, self.wanem3_eth1), 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'ip prefix-list aspath1 permit %s' % self.static2_32, 'route-map aspath1 permit 10',
                'match ip address prefix-list aspath1', 'set as-path prepend 1 2 3 4 5', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'route-map new1 permit 10', 'set community 1:2 1:3 1:4 1:5 1:6 1:7',
                'set as-path prepend 1 2 3 4 5 6', 'ip address prefix-lists aspath1', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'router bgp 250', 'neighbor %s route-map new1 out' % self.sp1_wan2, 'redistribute static',
                'neighbor %s send-community' % self.sp1_wan2, 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

    def VR8_redistribute_to_SP_3000(self):
        vrc1 = ['config t', (('ip route %s 255.255.255.255 %s')) % (self.static2, self.tga5_eth1), 'exit']
        for x in vrc1:
            self.vrs[2]['vr_sess'].execute(x)

        vrc1 = ['config t', 'ip prefix-list aspath1 permit %s' % self.static2_32, 'route-map aspath1 permit 10',
                'match ip address prefix-list aspath1', 'exit', 'exit']
        for x in vrc1:
            self.vrs[2]['vr_sess'].execute(x)

        vrc1 = ['config t', 'router bgp 3000', 'neighbor %s route-map aspath1 out' % self.sp1_lan2,
                'redistribute static', 'exit', 'exit']
        for x in vrc1:
            self.vrs[2]['vr_sess'].execute(x)

    def SP1_has_VR5_route(self):
        count = found = 0
        while count < 12:
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.static2_32)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP1 subnet route table " % self.static2_32)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP1 subnet route table. Loop number: %s " % (self.static2_32, count))
            count = count + 1

        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP1 subnet route table " % self.static2_32)
            raise AssertionError(" == Not find %s in SP1 subnet route table " % self.static2_32)

    def SP2_has_VR5_route(self):
        count = found = 0
        while count < 12:
            time.sleep(10)
            flag1 = self.sp2.Show_Subnet_Dump(self.static2_32)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.static2_32)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP2 subnet route table. Loop number: %s " % (self.static2_32, count))
            count = count + 1

        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP2 subnet route table " % self.static2_32)
            raise AssertionError(" == Not find %s in SP2 subnet route table " % self.static2_32)

    def SP2_has_NO_VR5_route(self):
        count = found = 0
        while count < 12:
            time.sleep(10)

            flag1 = self.sp2.Show_Subnet_Dump(self.static2_32)
            self.step.genInfo(flag1)
            if flag1 == 0:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.static2_32)
                found = 1
                break
            else:
                self.step.genInfo(
                    " Still found %s in SP2 subnet route table. Loop number: %s " % (self.static2_32, count))
                found = 0
            count = count + 1

        if found == 0:
            self.step.genInfo(" Still found %s in SP2 subnet route table " % self.static2_32)
            raise AssertionError(" == Still found %s in SP2 subnet route table " % self.static2_32)

    def check_VR6_NOT_recvd_route(self):
        self.sp1flag2 = 0
        self.count = 0

        while self.count < 6:
            time.sleep(10)
            vrc4 = ['show ip bgp %s' % self.static2_32]
            # vrc4=[ 'show ip bgp %s' % self.static2]
            for x in vrc4:
                self.out1 = self.vrs[1]['vr_sess'].execute(x)
            m1 = re.search(r'Network not in table', self.out1)
            if m1 != None:
                self.step.genInfo(" VR6 Not received %s." % self.static2_32)
                self.sp1flag2 = 1
                self.count = 100
            else:
                self.step.genInfo(" VR6 still received %s." % self.static2_32)

            self.count = self.count + 1

        if self.count != 101:
            self.step.genInfo(" VR6 still received %s. " % self.static2_32)
            raise AssertionError(" VR6 still received %s. " % self.static2_32)

    def check_VR15_NOT_recvd_route(self):
        self.sp1flag2 = 0
        self.count = 0

        while self.count < 6:
            time.sleep(10)
            vrc4 = ['show ip bgp %s' % self.static2_32]
            for x in vrc4:
                self.out1 = self.vrs[1]['vr_sess'].execute(x)
            m1 = re.search(r'Network not in table', self.out1)
            if m1 != None:
                self.step.genInfo(" VR15 Not received %s." % self.static2_32)
                self.sp1flag2 = 1
                self.count = 100
            else:
                self.step.genInfo(" VR15 still received %s." % self.static2_32)
            self.count = self.count + 1

        if self.count != 101:
            self.step.genInfo(" VR15 still received %s. " % self.static2_32)
            raise AssertionError(" VR15 still received %s. " % self.static2_32)

    def get_ASPropagate_status(self):
        # self.ospfc=['bgp as-path-advertise enable']
        # self.ospfc=['show bgp summary']
        # self.s1 = self.sp1.config_SP_OSPF(self.ospfc)
        self.s1 = self.spsessions[0].execute('show bgp summary')

        m = re.search(r'Remote AS path advertisement: (\w+)', self.s1)
        if m != None:
            return m.group(1)

    def get_ASPropagate_status_SP2(self):
        # self.ospfc=['bgp as-path-advertise enable']
        # self.ospfc=['show bgp summary']
        # self.s1 = self.sp1.config_SP_OSPF(self.ospfc)
        self.s1 = self.spsessions[1].execute('show bgp summary')

        m = re.search(r'Remote AS path advertisement: (\w+)', self.s1)
        if m != None:
            return m.group(1)

    def config_ASin_VR(self):
        self.vrc1 = ['show ip bgp %s' % self.static1_32]
        for x in self.vrc1:
            self.out1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)

    def check_SP1_has_ASpath(self):
        time.sleep(10)
        self.sp1flag1 = 0
        self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
        # self.step.genInfo(json.dumps(self.route1, indent=4))
        self.route2 = self.route1.split('\n')
        # self.step.genInfo(json.dumps(self.route2, indent=4))
        self.route3 = []
        for x in self.route2:
            a1 = x.replace('\r', '')
            self.route3.append(a1)
        # self.step.genInfo(json.dumps(self.route3, indent=4))
        for x in self.route3:
            self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
            if self.m != None:
                self.route4 = x.split('|')
                self.step.genInfo(" =========================================== ")
                # self.step.genInfo(json.dumps(self.route4, indent=4))
                for y in self.route4:
                    self.step.genInfo(y)
                    y.replace(' ', '')
                    self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5", y)
                    self.m1 = re.search(r"250,1,2,3,4,5", y)
                    if self.m1 != None or self.m2 != None:
                        self.step.genInfo("Found AS path of %s in SP1. Correct. " % self.static2_32)
                        self.sp1flag1 = 1
                        break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP1 has %s but it does not have AS path." % self.static2_32)
            raise AssertionError("SP1 has %s but it does not have AS path." % self.static2_32)

    def check_SP1_has_ASpath_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5", y)
                                self.m1 = re.search(r"250,1,2,3,4,5", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo("Found AS path of %s in SP1. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP1 has %s but it does not have AS path." % self.static2_32)
            raise AssertionError("SP1 has %s but it does not have AS path." % self.static2_32)

    def check_SP1_has_NO_ASpath(self):
        time.sleep(10)
        self.sp1flag1 = 0
        self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
        # self.step.genInfo(json.dumps(self.route1, indent=4))
        self.route2 = self.route1.split('\n')
        # self.step.genInfo(json.dumps(self.route2, indent=4))
        self.route3 = []
        for x in self.route2:
            a1 = x.replace('\r', '')
            self.route3.append(a1)
        # self.step.genInfo(json.dumps(self.route3, indent=4))
        for x in self.route3:
            self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
            if self.m != None:
                self.route4 = x.split('|')
                self.step.genInfo(" =========================================== ")
                # self.step.genInfo(json.dumps(self.route4, indent=4))
                for y in self.route4:
                    self.step.genInfo(y)
                    y.replace(' ', '')
                    self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5", y)
                    self.m1 = re.search(r"250,1,2,3,4,5", y)
                    if self.m1 != None or self.m2 != None:
                        self.step.genInfo("Still found AS path of %s in SP1. Not Correct. " % self.static2_32)
                        self.sp1flag1 = 1
                        break

        if self.sp1flag1 == 1:
            self.step.genInfo("SP1 has %s with its AS path." % self.static2_32)
            raise AssertionError("SP1 has %s with its AS path." % self.static2_32)
        else:
            self.step.genInfo("SP1 has %s, it does not have AS path. Correct." % self.static2_32)

    def check_SP1_has_NO_ASpath_loop(self):
        self.sp1flag1 = 0
        for self.cnt in range(2):
            time.sleep(10)
            if self.sp1flag1 == 0:
                self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                # self.step.genInfo(json.dumps(self.route3, indent=4))
                for x in self.route3:
                    self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                    if self.m != None:
                        self.route4 = x.split('|')
                        self.step.genInfo(" =========================================== ")
                        # self.step.genInfo(json.dumps(self.route4, indent=4))
                        for y in self.route4:
                            self.step.genInfo(y)
                            y.replace(' ', '')
                            self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5", y)
                            self.m1 = re.search(r"250,1,2,3,4,5", y)
                            if self.m1 != None or self.m2 != None:
                                self.step.genInfo("Still found AS path of %s in SP1. Not Correct. " % self.static2_32)
                                self.sp1flag1 = 0
                                break
                            else:
                                self.sp1flag1 = 1
            else:
                break

        if self.sp1flag1 == 0:
            self.step.genInfo("SP1 has %s with its AS path." % self.static2_32)
            raise AssertionError("SP1 has %s with its AS path." % self.static2_32)
        else:
            self.step.genInfo("SP1 has %s, it does not have AS path. Correct." % self.static2_32)

    def check_SP2_has_ASpath(self):
        time.sleep(10)
        self.sp1flag1 = 0
        self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
        # self.step.genInfo(json.dumps(self.route1, indent=4))
        self.route2 = self.route1.split('\n')
        # self.step.genInfo(json.dumps(self.route2, indent=4))
        self.route3 = []
        for x in self.route2:
            a1 = x.replace('\r', '')
            self.route3.append(a1)
        # self.step.genInfo(json.dumps(self.route3, indent=4))
        for x in self.route3:
            self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
            if self.m != None:
                self.route4 = x.split('|')
                self.step.genInfo(" =========================================== ")
                # self.step.genInfo(json.dumps(self.route4, indent=4))
                for y in self.route4:
                    self.step.genInfo(y)
                    self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5", y)
                    self.m1 = re.search(r"250,1,2,3,4,5", y)
                    if self.m1 != None or self.m2 != None:
                        self.step.genInfo("Found AS path of %s in SP2. Correct. " % self.static2_32)
                        self.sp1flag1 = 1
                        break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP2 has %s but it does not have AS path." % self.static2_32)
            raise AssertionError("SP2 has %s but it does not have AS path." % self.static2_32)

    def check_SP2_has_ASpath_loop(self):
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5", y)
                                self.m1 = re.search(r"250,1,2,3,4,5", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo("Found AS path of %s in SP2. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break

            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP2 has %s but it does not have AS path." % self.static2_32)
            raise AssertionError("SP2 has %s but it does not have AS path." % self.static2_32)

    def check_SP2_has_250_ASpath_loop(self):
        self.sp1flag1 = 0
        matchf1 = matchf2 = matchf3 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                self.m1 = re.search(r"250", y)
                                if self.m1 != None:
                                    matchf1 = 1
                                y.replace(' ', '')
                                self.m3 = re.search(r"250 ,1 ,2 ,3 ,4 ,5", y)
                                if self.m3 != None:
                                    matchf3 = 1
                                self.m2 = re.search(r"250,1,2,3,4,5", y)
                                if self.m2 != None:
                                    matchf2 = 1
                                if (self.m1 != None and self.m2 == None) or (
                                        self.m1 != None and self.m3 == None):  # self.m2 == None:
                                    self.step.genInfo("Found AS path of %s in SP2. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break

            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP2 has %s but it does not have AS path." % self.static2_32)
            raise AssertionError("SP2 has %s but it does not have AS path." % self.static2_32)

    def check_SP1_has_250_ASpath_loop(self):
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                self.m1 = re.search(r"250", y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250,1,2,3,4,5", y)
                                self.m3 = re.search(r"250 ,1 ,2 ,3 ,4 ,5", y)
                                if (self.m1 != None and self.m2 == None) or (
                                        self.m1 != None and self.m3 == None):  # self.m2 == None
                                    self.step.genInfo("Found AS path of %s in SP2. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break

            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP2 has %s but it does not have AS path." % self.static2_32)
            raise AssertionError("SP2 has %s but it does not have AS path." % self.static2_32)

    def check_SP2_has_NO_ASpath(self):
        time.sleep(10)
        self.sp1flag1 = 0
        self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
        # self.step.genInfo(json.dumps(self.route1, indent=4))
        self.route2 = self.route1.split('\n')
        # self.step.genInfo(json.dumps(self.route2, indent=4))
        self.route3 = []
        for x in self.route2:
            a1 = x.replace('\r', '')
            self.route3.append(a1)
        # self.step.genInfo(json.dumps(self.route3, indent=4))
        for x in self.route3:
            self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
            if self.m != None:
                self.route4 = x.split('|')
                self.step.genInfo(" =========================================== ")
                # self.step.genInfo(json.dumps(self.route4, indent=4))
                for y in self.route4:
                    self.step.genInfo(y)
                    y.replace(' ', '')
                    self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5", y)
                    self.m1 = re.search(r"250,1,2,3,4,5", y)
                    if self.m1 != None or self.m2 != None:
                        self.step.genInfo("Still find AS path of %s in SP2. Not Correct. " % self.static2_32)
                        self.sp1flag1 = 1
                        break

        if self.sp1flag1 == 1:
            self.step.genInfo("SP2 has %s, it still has AS path." % self.static2_32)
            raise AssertionError("SP2 has %s, it still has AS path." % self.static2_32)
        else:
            self.step.genInfo("SP2 has %s, it does not have AS path. Correct." % self.static2_32)

    def check_SP2_has_NO_ASpath_loop(self):
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5", y)
                                self.m1 = re.search(r"250,1,2,3,4,5", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo(
                                        "Still find AS path of %s in SP2. Not Correct. " % self.static2_32)
                                    self.sp1flag1 = 0
                                    break

            else:
                break

        if self.sp1flag1 == 0:
            self.step.genInfo("SP2 has %s, it still has AS path." % self.static2_32)
            raise AssertionError("SP2 has %s, it still has AS path." % self.static2_32)
        else:
            self.step.genInfo("SP2 has %s, it does not have AS path. Correct." % self.static2_32)

    def check_VR6_recvd_120_250_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp1_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            # self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'120 250 1 2 3 4 5', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR6 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.step.genInfo("self.count : %s" % self.count)
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR6 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR6 received %s but has no AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR6 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR6_recvd_120_250_ASPath_only(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp1_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            # self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'120 250', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR6 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.step.genInfo("self.count : %s" % self.count)
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR6 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR6 received %s but has no AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR6 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR6_recvd_250_ASPath_only(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp1_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            # self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250', x)
                    self.m2 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 != None and self.m2 == None:
                        self.step.genInfo("This VR6 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.step.genInfo("self.count : %s" % self.count)
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR6 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR6 received %s but has no AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR6 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR6_recvd_ASPath_1(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp1_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            # self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m2 = re.search(r'250 1 2 3 4 5', x)
                    if self.m2 != None:
                        self.step.genInfo("This VR6 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.step.genInfo("self.count : %s" % self.count)
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR6 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR6 received %s but has no AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR6 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR6_ibgp_recvd_six_ASPath_1(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp1_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            # self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m2 = re.search(r'250 1 2 3 4 5 6', x)
                    if self.m2 != None:
                        self.step.genInfo("This VR6 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.step.genInfo("self.count : %s" % self.count)
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR6 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR6 received %s but has no AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR6 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR6_has_250_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp1_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            # self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250', x)
                    self.m2 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 != None and self.m2 == None:
                        self.step.genInfo("This VR6 has %s with correct only 250 AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.step.genInfo("self.count : %s" % self.count)
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR6 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR6 received %s but has no AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR6 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR6_NOT_recvd_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp1_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 == None:
                        self.step.genInfo("This VR6 has %s with no extended AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR6 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR6 received %s but has extended AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR6 does not have %s or the route has extended AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR6_ibgp_NOT_recvd_six_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp1_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250 1 2 3 4 5 6', x)
                    if self.m1 == None:
                        self.step.genInfo("This VR6 has %s with no extended AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR6 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR6 received %s but has extended AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR6 does not have %s or the route has extended AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR15_recvd_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR15 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR15 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR15 received %s but has no AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR15 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR15_recvd_250_ASPath_only(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250', x)
                    self.m2 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 != None and self.m2 == None:
                        self.step.genInfo("This VR15 has %s with correct AS Path- 250 only." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR15 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR15 received %s but has no AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR15 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR13_recvd_250_ASPath_only(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan1]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250', x)
                    self.m2 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 != None and self.m2 == None:
                        self.step.genInfo("This VR13 has %s with correct AS Path- 250 only." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR13 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR13 received %s but has no AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR13 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR15_has_No_200_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'200', x)
                    self.m2 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 == None and self.m2 == None:
                        self.step.genInfo("This VR15 has %s with correct NO AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR15 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR15 received %s but has AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR15 does not have %s or the route has AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR15_NOT_recvd_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 == None:
                        self.step.genInfo("This VR15 has %s with correct NO AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR15 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR15 received %s but has AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR15 does not have %s or the route has AS Path or incorrect AS PAth. " % self.static2_32)

    def AS_check_VR15_NOT_recvd_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 == None:
                        self.step.genInfo("This VR15 has %s with correct NO AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR15 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR15 received %s but has AS Path or incorrect AS PAth. " % self.static2_32)
            raise AssertionError(
                " VR15 does not have %s or the route has AS Path or incorrect AS PAth. " % self.static2_32)

    def SP1_show_subnet_ASPath(self):
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.out1 = self.spsessions[0].execute('show subnet')
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                m = re.search(r'%s' % self.static2_32, x)
                if m != None:
                    m1 = re.search(r'250 ,1 ,2 ,3 ,4 ,5', x)
                    if m1 != None:
                        self.step.genInfo(" SP1 has %s with as path 250,1,2,3,4,5. " % self.static2_32)
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.count != 101:
            self.step.genInfo(" SP1 either has no route %s or it does not have correct as path. " % self.static2_32)
            raise AssertionError(" SP1 either has no route %s or it does not have correct as path. " % self.static2_32)

    # ########################################

    def __cleanup_Overlay(self, ol):
        self.ol = ol
        # get how many appliance and get the appliances are for this test case
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=4))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['bgpreg-ecva', 'bgpreg-ecvb']]]
        self.step.genInfo("Here is self.nepks_selected : %s " % self.nepks_selected)

        # delete the overlay applied on appliance
        ol_applied_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION)
        self.step.genInfo("THE value of ol_applied_data : %s" % ol_applied_data)
        for ol_id in ol_applied_data:
            if len(ol_applied_data[ol_id]) > 0:
                for nepk_id in ol_applied_data[ol_id]:
                    if nepk_id in self.nepks_selected:
                        self.gmsrest.removeApplyOverlay(nepk=nepk_id, overlayid=ol_id)

                        # get the existing overlay id
        ols = self.gmsrest.getOverlays()
        self.step.genInfo(json.dumps(ols, indent=4))
        ids = [x['id'] for x in ols]
        self.step.genInfo("Here is ids : %s" % ids)
        self.ids_select = [x['id'] for x in [x for x in ols if x['name'] == self.ol]]
        self.step.genInfo("Here is self.ids_select : %s" % self.ids_select)

        # delete the overlay which has the same same as the one will be created in the next step.
        for id in self.ids_select:
            self.gmsrest.delOverlays(id=id)

    def delete_Overlay(self):
        self.ol = 'OTest7'
        self.__cleanup_Overlay(self.ol)

    def __buildOverlay(self):
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.acl_name = "anything"
        self.ol = 'OTest7'
        # spip1 = self.sps[0]["mgmt_addr"]
        # spip2 = self.sps[1]["mgmt_addr"]
        self.original_AD_values()

        self.sp1.remove_label()
        self.sp2.remove_label()
        # self.__cleanup_ping()
        self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.sp2.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])

        subnet_data = {
            "ipv4": [
                (lab_credentials.get('ip_3075') + "/24"),

            ],
            "ipv6": [
                (lab_credentials.get('ip6_0836') + "/16")
            ],
            "nonDefaultRoutes": "false"
        }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)

        # TO SET THE APPLIANCE INTERFACE TO LABEL
        self.step.genStep(" SET THE APPLIANCEs INTERFACE TO LABEL. ")
        self.ospfc = ['system router rtr4 ip %s label 1' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['system router rtr5 ip %s label 2' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['system router rtr4 ip %s label 1' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)

        # create acl in appliances
        self.step.genStep("Add acl on both appliances.")
        for spsession in self.spsessions:
            spsession.execute('no access-list %s 10' % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        # create overlay AnyTraffic , appliance ACL, and apply overlay to appliance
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
                                       "primary": ["2"], "backup": []}
                                   }
                }

        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=4))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['bgpreg-ecva', 'bgpreg-ecvb']]]
        self.gmsrest.addApplyOverlays(nepk=self.nepks_selected, overlayid=self.ol_id)

        # check overlay is up
        self.step.genStep(" CHECK OVERLAY IS UP. ")

        # self.flowHelp.verifyTunnelsUpCount(self.spsessions, 3, loops=40, interval=20, passthroughinclude=True)
        # self.flowHelp.verifyTunnelsUpCount([self.spsessions[0]], 4, loops=40, interval=20, passthroughinclude=True)
        # self.verifyTunnelsUpCount([self.spsessions[0]], 4, loops=40, interval=20, passthroughinclude=True)
        # self.verifyTunnelsUpCount([self.spsessions[1]], 3, loops=40, interval=20, passthroughinclude=True)
        self.verifyTunnelsUpCount([self.spsessions[0]], 2, loops=20, passthroughinclude=False)
        self.verifyTunnelsUpCount([self.spsessions[1]], 2, loops=20, passthroughinclude=False)

        # enable wan, lan subnet share in both SPs.
        self.ospfc = ['system auto-subnet add-local-lan enable', 'system auto-subnet add-local-wan enable',
                      'system auto-subnet enable']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.ospfc = ['system auto-subnet add-local-lan enable', 'system auto-subnet add-local-wan enable',
                      'system auto-subnet enable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['system auto-subnet bgp-redistribute enable']
        self.sp2.config_SP_OSPF(self.ospfc)

        # create static route to self.tga1_eth1 in SP1 and advertize to SP2
        self.step.genStep(" Config static route to self.tga1_eth1 in SP1 and advertize to SP2. ")
        self.ospfc = ['subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['subnet %s nexthop %s advertize enable' % (self.tga1Eth1_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['subnet %s nexthop %s advertize-bgp disable' % (self.tga1Eth1_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['subnet %s nexthop %s advertize-ospf disable' % (self.tga1Eth1_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

    # #############################################################################################################
    # Following is for VR13 library

    def NextHopSelf_VR5_ebgp_VR13_ebgp(self):
        self.step.genStep(" Login VR5, VR13")
        self.vr_names = ["VR5", "VR13"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr5 = OSPF_VR_lib()
        self.vr6 = OSPF_VR_lib()

        v1 = self.vrs[0]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[0]['vr_sess'].execute("terminal length 0", timeout=180)
        v1 = self.vrs[1]['vr_sess'].execute("enable", timeout=180)
        v1 = self.vrs[1]['vr_sess'].execute("terminal length 0", timeout=180)

        self.step.genInfo(" Clean up VR5 config if there is bgp or ospf config. ")
        out1 = self.vrs[0]['vr_sess'].execute("show run", timeout=180)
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

        self.step.genInfo(" Clean up VR6 config if there is bgp or ospf config. ")
        out1 = self.vrs[1]['vr_sess'].execute("show run", timeout=180)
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

    def config_VR13_SP2Lan1_ebgp(self):
        self.vr6cli = ["config t", "router bgp 400", "bgp router-id %s" % self.vrb13routerid,
                       "neighbor %s remote-as 200" % self.sp2_lan1,
                       "neighbor %s soft-reconfiguration inbound" % self.sp2_lan1, "exit", "exit"]
        for x in self.vr6cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)
        if self.version821:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp2routerid, 'bgp asn 200',
                          'bgp neighbor %s remote-as 400' % self.vrb13_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_inbound_br inbound' % self.vrb13_g2,
                          'bgp neighbor %s route-map default_rtmap_bgp_outbound_br outbound' % self.vrb13_g2,
                          'bgp enable']
        else:
            self.ospfc = ['bgp disable', 'ospf disable', 'bgp router-id %s' % self.sp2routerid, 'bgp asn 200',
                          'bgp neighbor %s remote-as 400 branch' % self.vrb13_g2, 'bgp enable']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP2 Lan1, VRB13 eBGP is established ")
        bgpup = self.sp2.ChkBGPState(self.vrb13_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP2 Lan1 ebgp with VRB13 is UP.')
        else:
            self.step.genInfo('== SP2 Lan1 ebgp with VRB13 is NOT up. ==')
            assert_equal(bgpup, '1')

    def check_VR13_recvd_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan1]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'200 250 1 2 3 4 5', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR13 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR13 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR13 received %s but has no AS Path or incorrect AS PAth. Correct 200,250,1,2,3,4,5" % self.static2_32)
            raise AssertionError(
                " VR13 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR15_recvd_ASPath_forNOLoop(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'120 250 1 2 3 4 5', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR13 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR13 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR13 received %s but has no AS Path or incorrect AS PAth. Correct 200,250,1,2,3,4,5" % self.static2_32)
            raise AssertionError(
                " VR13 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR8_recvd_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.vrb15_g4]
            for x in self.vrc1:
                self.out1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'2000 120 250 1 2 3 4 5', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR8 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR8 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR8 received %s but has no AS Path or incorrect AS PAth. Correct 2000,120,250,1,2,3,4,5" % self.static2_32)
            raise AssertionError(
                " VR8 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR13_NOT_recvd_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan1]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 == None:
                        self.step.genInfo(
                            "This VR13 has %s with correct NO AS Path. Correct AS only 200" % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR13 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR13 received %s but has AS Path or incorrect AS PAth. Correct AS only 200. " % self.static2_32)
            raise AssertionError(
                " VR13 does not have %s or the route has AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR13_has_200_ASPath_only(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        while self.count < 12:
            time.sleep(10)
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan1]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'200', x)
                    self.m2 = re.search(r'200 250 1 2 3 4 5', x)
                    if self.m1 != None and self.m2 == None:
                        self.step.genInfo("This VR13 has %s with correct 200 AS Path Only." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR13 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR13 received %s but has AS Path or incorrect AS PAth. Correct AS 200 only. " % self.static2_32)
            raise AssertionError(
                " VR13 does not have %s or the route has AS Path or incorrect AS PAth. " % self.static2_32)

    def check_SP1_has_six_ASpath_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5 ,6", y)
                                self.m1 = re.search(r"250,1,2,3,4,5,6", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo("Found AS path of %s in SP1. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP1 has %s but it does not have 6 AS path." % self.static2_32)
            raise AssertionError("SP1 has %s but it does not have 6 AS path." % self.static2_32)

    def check_SP1_has_NO_six_ASpath_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            self.step.genInfo(" self.cnt : %s" % self.cnt)
            self.step.genInfo("self.sp1flag1 : %s" % self.sp1flag1)
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    self.route3.sort()
                    self.step.genInfo(" What ")
                    self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5 ,6", y)
                                self.m1 = re.search(r"250,1,2,3,4,5,6", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo("STill find AS path of %s in SP1.  " % self.static2_32)
                                    self.sp1flag1 = 0
                                    break
                                else:
                                    self.sp1flag1 = 1
            else:
                break

        self.step.genInfo("why still fail ??? self.sp1flag1 : %s" % self.sp1flag1)
        if self.sp1flag1 == 0:
            self.step.genInfo("SP1 has %s but it still has 6 AS path." % self.static2_32)
            raise AssertionError("SP1 has %s but it still has 6 AS path." % self.static2_32)

    '''        
    def check_SP1_has_NO_six_ASpath_loop_1(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            self.step.genInfo(" self.cnt : %s" % self.cnt) 
            self.step.genInfo("self.sp1flag1 : %s" % self.sp1flag1) 
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')    
                #self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                #self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    #self.step.genInfo(json.dumps(self.route3, indent=4))
                    self.route3.sort() 
                    self.step.genInfo(" What ")                    
                    self.step.genInfo(json.dumps(self.route3, indent=4))                    
                    for x in self.route3:        
                        self.m = re.search(r'<redacted-ip>\/32', x)
                        if self.m != None:            
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            #self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y) 
                                self.m1 = re.search(r"250 ,1 ,2 ,3 ,4 ,5 ,6", y)
                                if self.m1 != None:
                                    self.step.genInfo("STill find AS path of %s in SP1.  " % self.static2_32 )
                                    self.sp1flag1 = 0
                                    break
                                else: 
                                    self.sp1flag1 = 1
            else:
                break 
                                                  
        if self.sp1flag1 != 1:                
            self.step.genInfo("SP1 has %s but it still has 6 AS path." % self.static2_32)
            raise AssertionError("SP1 has %s but it still has 6 AS path." % self.static2_32)                
        else:
            self.step.genInfo("SP1 has %s with no AS path." % self.static2_32)  
        '''

    def check_SP1_has_six_community_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                self.m1 = re.search(r"1:2,1:3,1:4,1:5,1:6,1:7", y)
                                if self.m1 != None:
                                    self.step.genInfo("Found 6 community of %s in SP1. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP1 has %s but it does not have community." % self.static2_32)
            raise AssertionError("SP1 has %s but it does not have community." % self.static2_32)
        else:
            self.step.genInfo("SP1 has %s but it has community." % self.static2_32)

    def check_SP2_has_six_ASpath_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5 ,6", y)
                                self.m1 = re.search(r"250,1,2,3,4,5,6", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo("Found AS path of %s in SP2. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP2 has %s but it does not have 6 AS path." % self.static2_32)
            raise AssertionError("SP2 has %s but it does not have 6 AS path." % self.static2_32)

    def check_SP2_has_NO_six_ASpath_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5 ,6", y)
                                self.m1 = re.search(r"250,1,2,3,4,5,6", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo("Found AS path of %s in SP2. Correct. " % self.static2_32)
                                    self.sp1flag1 = 0
                                    break
                                else:
                                    self.sp1flag1 = 1
            else:
                break

        if self.sp1flag1 == 0:
            self.step.genInfo("SP2 has %s but it still has 6 AS path." % self.static2_32)
            raise AssertionError("SP2 has %s but it still has 6 AS path." % self.static2_32)
        else:
            self.step.genInfo("SP2 has %s with no AS path." % self.static2_32)

    def check_SP2_has_six_community_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                self.m1 = re.search(r"1:2,1:3,1:4,1:5,1:6,1:7", y)
                                if self.m1 != None:
                                    self.step.genInfo("Found 6 community of %s in SP2. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP2 has %s but it does not have 6 community." % self.static2_32)
            raise AssertionError("SP2 has %s but it does not have 6 community." % self.static2_32)

    def check_VR13_recvd_six_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0

        while self.count < 12:
            time.sleep(10)
            # self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan1]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'200 250 1 2 3 4 5 6', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR13 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR13 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR13 received %s but has no AS Path or incorrect AS PAth. Correct 200,250,1,2,3,4,5,6" % self.static2_32)
            raise AssertionError(
                " VR13 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR13_NO_recvd_six_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0

        while self.count < 12:
            time.sleep(10)
            # self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan1]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'200 250 1 2 3 4 5 6', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR13 has %s STill with AS Path." % self.static2_32)
                        self.sp1flag3 = 0
                    else:
                        self.sp1flag3 = 1
            if self.sp1flag3 == 1:
                self.count = 100
            else:
                self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR13 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR13 received %s but still has AS Path or incorrect AS PAth. Correct 200,250,1,2,3,4,5,6" % self.static2_32)
            raise AssertionError(
                " VR13 does not have %s or the route still has AS Path or incorrect AS PAth. " % self.static2_32)

    def check_ebgp_VR6_recvd_six_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0

        while self.count < 12:
            time.sleep(10)
            self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp1_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'120 250 1 2 3 4 5 6', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR6 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR6 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR6 received %s but has no AS Path or incorrect AS PAth. Correct 120,250,1,2,3,4,5,6" % self.static2_32)
            raise AssertionError(
                " VR6 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_ibgp_VR6_recvd_six_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0

        while self.count < 12:
            time.sleep(10)
            self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp1_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250 1 2 3 4 5 6', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR6 has %s with correct AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR6 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR6 received %s but has no AS Path or incorrect AS PAth. Correct 120,250,1,2,3,4,5,6" % self.static2_32)
            raise AssertionError(
                " VR6 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR13_recvd_six_community(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        self.vrc1 = ['config t', 'ip bgp-community new-format', 'exit']
        for x in self.vrc1:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)

        while self.count < 12:
            time.sleep(10)
            self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp %s' % self.static2_32]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.m10 = re.search(r'Network not in table', self.out1)
            if self.m10 != None:
                self.step.genInfo(" VR13 does not have %s in route table." % self.static2_32)
                raise AssertionError(" VR13 does not have %s in route table." % self.static2_32)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            for x in self.out2:
                self.m = re.search(r'Community: (1:2 1:3 1:4 1:5 1:6 1:7)', x)
                if self.m != None:
                    self.step.genInfo("This VR13 has %s with correct 6 community." % self.static2_32)
                    self.sp1flag3 = 1
                    self.count = 100
                    break
            self.count = self.count + 1

        if self.sp1flag3 != 1:
            self.step.genInfo(" VR13 received %s but has no 6 community." % self.static2_32)
            raise AssertionError(" VR13 received %s but has no 6 community. " % self.static2_32)

    def check_VR6_recvd_six_community(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        self.vrc1 = ['config t', 'ip bgp-community new-format', 'exit']
        for x in self.vrc1:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)

        while self.count < 12:
            time.sleep(10)
            # self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp %s' % self.static2_32]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.m10 = re.search(r'Network not in table', self.out1)
            if self.m10 != None:
                self.step.genInfo(" VR6 does not have %s in route table." % self.static2_32)
                raise AssertionError(" VR6 does not have %s in route table." % self.static2_32)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            for x in self.out2:
                self.m = re.search(r'Community: (1:2 1:3 1:4 1:5 1:6 1:7)', x)
                if self.m != None:
                    self.step.genInfo("This VR6 has %s with correct 6 community." % self.static2_32)
                    self.sp1flag3 = 1
                    self.count = 100
                    break
            self.count = self.count + 1

        if self.sp1flag3 != 1:
            self.step.genInfo(" VR6 received %s but has no 6 community." % self.static2_32)
            raise AssertionError(" VR6 received %s but has no 6 community. " % self.static2_32)

            # #############################################################################################################

    # Following is for 10 AS Path and 10 community VR15 library

    def VR5_redistribute_10ASPath_10Community_to_SP_250(self):
        vrc1 = ['config t', (('ip route %s 255.255.255.255 %s')) % (self.static2, self.wanem3_eth1), 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'ip prefix-list aspath1 permit %s' % self.static2_32, 'route-map aspath1 permit 10',
                'match ip address prefix-list aspath1', 'set as-path prepend 1 2 3 4 5', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'route-map new1 permit 10', 'set community 1:2 1:3 1:4 1:5 1:6 1:7 1:8 1:9 1:10 1:11',
                'set as-path prepend 1 2 3 4 5 6 7 8 9 10', 'ip address prefix-lists aspath1', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'router bgp 250', 'neighbor %s route-map new1 out' % self.sp1_wan2, 'redistribute static',
                'neighbor %s send-community' % self.sp1_wan2, 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

    def check_SP1_has_10_ASpath_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5 ,6 ,7 ,8 ,9 ,10", y)
                                self.m1 = re.search(r"250,1,2,3,4,5,6,7,8,9,10", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo("Found 10 AS path of %s in SP1. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP1 has %s but it does not have 10 AS path." % self.static2_32)
            raise AssertionError("SP1 has %s but it does not have 10 AS path." % self.static2_32)

    def check_SP1_has_NO_10_ASpath_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5 ,6 ,7 ,8 ,9 ,10", y)
                                self.m1 = re.search(r"250,1,2,3,4,5,6,7,8,9,10", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo("STill find 10 AS path of %s in SP1.  " % self.static2_32)
                                    self.sp1flag1 = 0
                                    break
                                else:
                                    self.sp1flag1 = 1


            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP1 has %s but it still has 10 AS path." % self.static2_32)
            raise AssertionError("SP1 has %s but it still has 10 AS path." % self.static2_32)

    def check_SP1_has_10_community_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                self.m1 = re.search(r"1:2,1:3,1:4,1:5,1:6,1:7,1:8,1:9,1:10,1:11", y)
                                if self.m1 != None:
                                    self.step.genInfo("Found 10 community of %s in SP1. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP1 has %s but it does not have 10 community." % self.static2_32)
            raise AssertionError("SP1 has %s but it does not have 10 community." % self.static2_32)

    def check_SP2_has_10_ASpath_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5 ,6 ,7 ,8 ,9 ,10", y)
                                self.m1 = re.search(r"250,1,2,3,4,5,6,7,8,9,10", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo("Found 11 AS path of %s in SP2. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break


            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP2 has %s but it does not have 10 AS path." % self.static2_32)
            raise AssertionError("SP2 has %s but it does not have 10 AS path." % self.static2_32)

    def check_SP2_has_NO_10_ASpath_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                y.replace(' ', '')
                                self.m2 = re.search(r"250 ,1 ,2 ,3 ,4 ,5 ,6 ,7 ,8 ,9 ,10", y)
                                self.m1 = re.search(r"250,1,2,3,4,5,6,7,8,9,10", y)
                                if self.m1 != None or self.m2 != None:
                                    self.step.genInfo("STill find 11 AS path of %s in SP2. Correct. " % self.static2_32)
                                    self.sp1flag1 = 0
                                    break
                                else:
                                    self.sp1flag1 = 1
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP2 has %s but it still has 10 AS path." % self.static2_32)
            raise AssertionError("SP2 has %s but it still has 10 AS path." % self.static2_32)

    def check_SP2_has_10_community_loop(self):
        self.cnt = 0
        self.sp1flag1 = 0
        for self.cnt in range(2):
            if self.sp1flag1 == 0:
                time.sleep(10)
                self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
                # self.step.genInfo(json.dumps(self.route1, indent=4))
                self.route2 = self.route1.split('\n')
                # self.step.genInfo(json.dumps(self.route2, indent=4))
                self.route3 = []
                for x in self.route2:
                    a1 = x.replace('\r', '')
                    self.route3.append(a1)
                    # self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search((lab_credentials.get('ip_0017') + r'\/32'), x)
                        if self.m != None:
                            self.route4 = x.split('|')
                            self.step.genInfo(" =========================================== ")
                            # self.step.genInfo(json.dumps(self.route4, indent=4))
                            for y in self.route4:
                                self.step.genInfo(y)
                                self.m1 = re.search(r"1:2,1:3,1:4,1:5,1:6,1:7,1:8,1:9,1:10,1:11", y)
                                if self.m1 != None:
                                    self.step.genInfo("Found 10 community of %s in SP2. Correct. " % self.static2_32)
                                    self.sp1flag1 = 1
                                    break
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("SP2 has %s but it does not have 10 community." % self.static2_32)
            raise AssertionError("SP2 has %s but it does not have 10 community." % self.static2_32)

    def check_VR15_recvd_250_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0

        while self.count < 12:
            time.sleep(10)
            self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250', x)
                    self.m2 = re.search(r'250 1 2 3 4 5', x)
                    if self.m1 != None and self.m2 == None:
                        self.step.genInfo("This VR15 has %s with correct 250 AS Path only." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR15 not received %s." % self.static2_32)
            self.step.genInfo(" OR VR15 received %s but has no 250 AS PAth." % self.static2_32)
            raise AssertionError(" VR15 does not have %s or the route has no 250 AS PAth. " % self.static2_32)

    def check_VR15_recvd_10_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0

        while self.count < 12:
            time.sleep(10)
            self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan2]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'250 1 2 3 4 5 6 7 8 9 10', x)
                    if self.m1 != None:
                        self.step.genInfo("This VR15 has %s with correct 10 AS Path." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR15 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR15 received %s but has no AS Path or incorrect AS PAth. Correct 200,250,1,2,3,4,5,6,7,8,9,10" % self.static2_32)
            raise AssertionError(
                " VR15 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def check_VR15_recvd_10_community(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0
        self.vrc1 = ['config t', 'ip bgp-community new-format', 'exit']
        for x in self.vrc1:
            self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)

        while self.count < 12:
            time.sleep(10)
            self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp %s' % self.static2_32]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.m10 = re.search(r'Network not in table', self.out1)
            if self.m10 != None:
                self.step.genInfo(" VR15 does not have %s in route table." % self.static2_32)
                raise AssertionError(" VR15 does not have %s in route table." % self.static2_32)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            for x in self.out2:
                self.m = re.search(r'Community: (1:2 1:3 1:4 1:5 1:6 1:7 1:8 1:9 1:10 1:11)', x)
                if self.m != None:
                    self.step.genInfo("This VR15 has %s with correct 6 community." % self.static2_32)
                    self.sp1flag3 = 1
                    self.count = 100
                    break
            self.count = self.count + 1

        if self.sp1flag3 != 1:
            self.step.genInfo(" VR15 received %s but has no 6 community." % self.static2_32)
            raise AssertionError(" VR15 received %s but has no 6 community. " % self.static2_32)

            # #############################################################################################################

    # Following is to pick the shortest AS path library

    # #############################################################################################################
    # Following is to change VR5 only redistribute community 

    def change_VR5_noAS_onlyCommunity(self):

        vrc1 = ['config t', (('ip route %s 255.255.255.255 %s')) % (self.static2, self.wanem3_eth1), 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'ip prefix-list aspath1 permit %s' % self.static2_32, 'route-map aspath1 permit 10',
                'match ip address prefix-list aspath1', 'set as-path prepend 1 2 3 4 5', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'route-map new2 permit 10', 'set community 1:2 1:3 1:4 1:5 1:6 1:7 1:8 1:9 1:10 1:11',
                'ip address prefix-lists aspath1', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'router bgp 250', 'neighbor %s route-map new2 out' % self.sp1_wan2, 'redistribute static',
                'neighbor %s send-community' % self.sp1_wan2, 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

    def change_VR5_noAS_onlyCommunity_forVR13(self):

        vrc1 = ['config t', (('ip route %s 255.255.255.255 %s')) % (self.static2, self.wanem3_eth1), 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'ip prefix-list aspath1 permit %s' % self.static2_32, 'route-map aspath1 permit 10',
                'match ip address prefix-list aspath1', 'set as-path prepend 1 2 3 4 5', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'route-map new3 permit 10', 'set community 1:2 1:3 1:4 1:5 1:6 1:7',
                'ip address prefix-lists aspath1', 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

        vrc1 = ['config t', 'router bgp 250', 'neighbor %s route-map new3 out' % self.sp1_wan2, 'redistribute static',
                'neighbor %s send-community' % self.sp1_wan2, 'exit', 'exit']
        for x in vrc1:
            self.vrs[0]['vr_sess'].execute(x)

    def check_VR13_only_has_200_250_ASPath(self):
        self.sp1flag2 = self.sp1flag3 = 0
        self.count = 0

        while self.count < 12:
            time.sleep(10)
            self.step.genInfo(" here here here .")
            # self.vrc1=['show ip bgp neighbor <redacted-ip> received-routes']
            self.vrc1 = ['show ip bgp neighbor %s received-routes' % self.sp2_lan1]
            for x in self.vrc1:
                self.out1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.out2 = self.out1.split('\n')
            self.step.genInfo(json.dumps(self.out2, indent=4))
            self.out3 = self.out2[7::]
            self.step.genInfo(" ======================================= ")
            self.step.genInfo(json.dumps(self.out3, indent=4))
            for x in self.out3:
                self.m = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
                if self.m != None:
                    self.sp1flag2 = 1
                    self.m1 = re.search(r'200 250', x)
                    self.m2 = re.search(r'200 250 1 2 3 4 5', x)
                    if self.m1 != None and self.m2 == None:
                        self.step.genInfo("This VR13 has %s with 200 250 AS Path only. Correct." % self.static2_32)
                        self.sp1flag3 = 1
                        self.count = 100
                        break
            self.count = self.count + 1

        if self.sp1flag2 != 1 or self.sp1flag3 != 1:
            self.step.genInfo(" VR13 not received %s." % self.static2_32)
            self.step.genInfo(
                " OR VR13 received %s but has no AS Path or incorrect AS PAth. Correct 200,250" % self.static2_32)
            raise AssertionError(
                " VR13 does not have %s or the route has no AS Path or incorrect AS PAth. " % self.static2_32)

    def SP1_how_many_1115(self):
        self.r10 = self.spsessions[0].execute('show subnet')
        self.r11 = self.r10.split('\n')
        self.step.genInfo(json.dumps(self.r11, indent=4))
        self.d1 = []
        for x in self.r11:
            self.ma10 = re.search((lab_credentials.get('ip_0017') + r'/32'), x)
            if self.ma10 != None:
                self.d1.append(x)
        if len(self.d1) == 0:
            self.step.genInfo((" There is No " + lab_credentials.get('ip_0017') + "/32 in SP1 show subnet. "))
            raise AssertionError((" There is No " + lab_credentials.get('ip_0017') + "/32 in SP1 show subnet. "))
        elif len(self.d1) == 1:
            self.step.genInfo((" There is One " + lab_credentials.get('ip_0017') + "/32, it is correct. Will check the source in next step. "))
        else:
            self.step.genInfo((" There is more than one " + lab_credentials.get('ip_0017') + "/32 in SP1 show subnet. It is wrong."))
            raise AssertionError((" There is more than one " + lab_credentials.get('ip_0017') + "/32 in SP1 show subnet. It is wrong."))

    def createRoutemapSub(self, app, map_name, map_type="subshare-out", action="permit"):
        """
        :param app: self.sps[0],self.sps[1]...
        :param map_type: subshare-out
        :param action:
        :return:
        """
        rtmap_data = {
            map_name: {
                "map_type": map_type,
                "prio": {
                    19: {
                        "match": {
                            "src_proto": "local"
                        },
                        "self": 19,
                        "comment": "",
                        "enabled": "true",
                        "gms_marked": "false",
                        "set": {
                            "action": action
                        }
                    },
                    20: {
                        "match": {
                            "src_proto": "ospf"
                        },
                        "self": 20,
                        "comment": "",
                        "enabled": "true",
                        "gms_marked": "false",
                        "set": {
                            "action": action
                        }
                    },
                    21: {
                        "match": {
                            "src_proto": "bgp"
                        },
                        "self": 21,
                        "comment": "",
                        "enabled": "true",
                        "gms_marked": "false",
                        "set": {
                            "action": action
                        }
                    }
                }
            }
        }
        self.step.genInfo(rtmap_data)
        out10 = appliancePostBySp(RestURL.REDISTRIBUTION_MAPTYPE_SUBNET_SHARE_OUT, rtmap_data, app)

    def delRoutemap(self, sp, map_name=[]):
        if map_name == []:
            cmds = ['system auto-subnet route-map default_rtmap_to_subsh outbound',
                    'ospf redistribute route-map default_rtmap_to_ospf outbound',
                    'no rtmap rtmapSub',
                    'no rtmap rtmapOSPF']
            list(map(lambda x: sp.execute(x), cmds))
        else:
            list(map(lambda x: sp.execute('no rtmap %s' % x), map_name))

    def AAtearDown(self):
        self.__cleanup_ping()
        self.__cleanup_Overlay(self.ol)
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
