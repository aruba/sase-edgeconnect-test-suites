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
from api.common.globals import GmsTestGlobals


class SystemVxoaBGPMultiHop(FlowsHelpers, unittest.TestCase):
    """
    Testbed is AdminDistanceBGPGracefulRestart
    Steps of this template:
    1)login VRs
    2)
    3)teardown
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
            self.step.genInfo("%s" % self.sps[0])
            self.step.genInfo(" *** *** *** ")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        self.beyond_9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.step.genInfo('beyond_821x: %s' % self.beyond_821x)
        self.sp1 = OSPF_SP_lib(self.spsessions[0], self.sps)
        self.sp2 = OSPF_SP_lib(self.spsessions[1], self.sps)
        self.gmsrest = GmsRest()
        self.gms_ip = GmsTestGlobals.getGMSHost()['mgmt_addr']
        self.step.genInfo('self.gms_ip: %s' % self.gms_ip)
        self.flowHelp = FlowsHelpers()
        self.flowthings = Flowlib()
        self.vrlib = OSPF_VR_lib()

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
        self.sp1routerid = self.lan0 + '.10'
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
        self.sp2routerid = self.sp2lan0 + '.10'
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
        self.wanem3eth1, self.wanem3eth1_zero = self.sp1.SPNetwork(self.tb_params['wanem3-eth1'])

        self.wanem3_eth2 = self.tb_params['wanem3-eth2']
        self.step.genInfo("self.wanem3_eth2= %s " % self.wanem3_eth2)
        self.wanem3_eth3 = self.tb_params['wanem3-eth3']
        self.step.genInfo("self.wanem3_eth3= %s " % self.wanem3_eth3)
        self.wanem3eth3, self.wanem3eth3_zero = self.sp1.SPNetwork(self.tb_params['wanem3-eth3'])

        self.wanem2Eth1, self.wanem2Eth1_zero = self.sp1.SPNetwork(self.tb_params['wanem2-eth1'])
        self.wanem2Eth1_with_zero = self.wanem2Eth1_zero + '/24'
        self.wanem2Eth2, self.wanem2Eth2_zero = self.sp1.SPNetwork(self.tb_params['wanem2-eth2'])
        self.wanem2Eth2_with_zero = self.wanem2Eth2_zero + '/24'

        self.wanem3Eth1, self.wanem3Eth1_zero = self.sp1.SPNetwork(self.tb_params['wanem3-eth1'])
        self.wanem3Eth1_with_zero = self.wanem3Eth1_zero + '/24'
        self.wanem3Eth3, self.wanem3Eth3_zero = self.sp1.SPNetwork(self.tb_params['wanem3-eth3'])
        self.wanem3Eth3_with_zero = self.wanem3Eth3_zero + '/24'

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
        self.vra2g5, self.vra2g5_zero = self.sp1.SPNetwork(self.tb_params['VR2-g5'])
        self.vra2g5_with_zero = self.vra2g5_zero + '/24'
        self.step.genInfo("self.vra2g2: %s, self.vra2g2_zero: %s, self.vra2g2_with_zero: %s" % (
        self.vra2g2, self.vra2g2_zero, self.vra2g2_with_zero))
        self.step.genInfo("self.vra2g3: %s, self.vra2g3_zero: %s, self.vra2g3_with_zero: %s" % (
        self.vra2g3, self.vra2g3_zero, self.vra2g3_with_zero))
        self.step.genInfo("self.vra2g4: %s, self.vra2g4_zero: %s, self.vra2g4_with_zero: %s" % (
        self.vra2g4, self.vra2g4_zero, self.vra2g4_with_zero))
        self.step.genInfo("self.vra2g5: %s, self.vra2g5_zero: %s, self.vra2g5_with_zero: %s" % (
        self.vra2g5, self.vra2g5_zero, self.vra2g5_with_zero))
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
        self.vra4_g4 = self.tb_params['VR4-g4']
        self.step.genInfo("self.vra4_g4 = %s " % self.vra4_g4)
        self.vra4_g5 = self.tb_params['VR4-g5']
        self.step.genInfo("self.vra4_g5 = %s " % self.vra4_g5)
        self.vra4g2, self.vra4g2_zero = self.sp1.SPNetwork(self.tb_params['VR4-g2'])
        self.vra4g2_with_zero = self.vra4g2_zero + '/24'
        self.vra4g3, self.vra4g3_zero = self.sp1.SPNetwork(self.tb_params['VR4-g3'])
        self.vra4g3_with_zero = self.vra4g3_zero + '/24'
        self.vra4g4, self.vra4g4_zero = self.sp1.SPNetwork(self.tb_params['VR4-g4'])
        self.vra4g4_with_zero = self.vra4g4_zero + '/24'
        self.vra4g5, self.vra4g5_zero = self.sp1.SPNetwork(self.tb_params['VR4-g5'])
        self.vra4g5_with_zero = self.vra4g5_zero + '/24'
        self.step.genInfo("self.vra4g2: %s, self.vra4g2_zero: %s, self.vra4g2_with_zero: %s" % (
        self.vra4g2, self.vra4g2_zero, self.vra4g2_with_zero))
        self.step.genInfo("self.vra4g3: %s, self.vra4g3_zero: %s, self.vra4g3_with_zero: %s" % (
        self.vra4g3, self.vra4g3_zero, self.vra4g3_with_zero))
        self.step.genInfo("self.vra4g4: %s, self.vra4g4_zero: %s, self.vra4g4_with_zero: %s" % (
        self.vra4g4, self.vra4g4_zero, self.vra4g4_with_zero))
        self.step.genInfo("self.vra4g5: %s, self.vra4g5_zero: %s, self.vra4g5_with_zero: %s" % (
        self.vra4g5, self.vra4g5_zero, self.vra4g5_with_zero))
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
        self.vra6_g6 = self.tb_params['VR6-g6']
        self.step.genInfo("self.vra6_g6 = %s " % self.vra6_g6)
        self.vra6_g7 = self.tb_params['VR6-g7']
        self.step.genInfo("self.vra6_g7 = %s " % self.vra6_g7)
        self.vra6g2, self.vra6g2_zero = self.sp1.SPNetwork(self.tb_params['VR6-g2'])
        self.vra6g2_with_zero = self.vra6g2_zero + '/24'
        self.vra6g3, self.vra6g3_zero = self.sp1.SPNetwork(self.tb_params['VR6-g3'])
        self.vra6g3_with_zero = self.vra6g3_zero + '/24'
        self.vra6g4, self.vra6g4_zero = self.sp1.SPNetwork(self.tb_params['VR6-g4'])
        self.vra6g4_with_zero = self.vra6g4_zero + '/24'
        self.vra6g5, self.vra6g5_zero = self.sp1.SPNetwork(self.tb_params['VR6-g5'])
        self.vra6g5_with_zero = self.vra6g5_zero + '/24'
        self.vra6g6, self.vra6g6_zero = self.sp1.SPNetwork(self.tb_params['VR6-g6'])
        self.vra6g6_with_zero = self.vra6g6_zero + '/24'
        self.vra6g7, self.vra6g7_zero = self.sp1.SPNetwork(self.tb_params['VR6-g7'])
        self.vra6g7_with_zero = self.vra6g7_zero + '/24'
        self.step.genInfo("self.vra6g2: %s, self.vra6g2_zero: %s, self.vra6g2_with_zero: %s" % (
        self.vra6g2, self.vra6g2_zero, self.vra6g2_with_zero))
        self.step.genInfo("self.vra6g3: %s, self.vra6g3_zero: %s, self.vra6g3_with_zero: %s" % (
        self.vra6g3, self.vra6g3_zero, self.vra6g3_with_zero))
        self.step.genInfo("self.vra6g4: %s, self.vra6g4_zero: %s, self.vra6g4_with_zero: %s" % (
        self.vra6g4, self.vra6g4_zero, self.vra6g4_with_zero))
        self.step.genInfo("self.vra6g5: %s, self.vra6g5_zero: %s, self.vra6g5_with_zero: %s" % (
        self.vra6g5, self.vra6g5_zero, self.vra6g5_with_zero))
        self.step.genInfo("self.vra6g6: %s, self.vra6g6_zero: %s, self.vra6g6_with_zero: %s" % (
        self.vra6g6, self.vra6g6_zero, self.vra6g6_with_zero))
        self.step.genInfo("self.vra6g7: %s, self.vra6g7_zero: %s, self.vra6g7_with_zero: %s" % (
        self.vra6g7, self.vra6g7_zero, self.vra6g7_with_zero))
        self.vra6routerid = self.vra6g3 + '.100'

        self.vra7_g2 = self.tb_params['VR7-g2']
        self.step.genInfo("self.vra7_g2 = %s " % self.vra7_g2)
        self.vra7_g3 = self.tb_params['VR7-g3']
        self.step.genInfo("self.vra7_g3 = %s " % self.vra7_g3)
        self.vra7_g4 = self.tb_params['VR7-g4']
        self.step.genInfo("self.vra7_g4 = %s " % self.vra7_g4)
        self.vra7_g5 = self.tb_params['VR7-g5']
        self.step.genInfo("self.vra7_g5 = %s " % self.vra7_g5)
        self.vra7_g6 = self.tb_params['VR7-g6']
        self.step.genInfo("self.vra7_g6 = %s " % self.vra7_g6)
        self.vra7_g7 = self.tb_params['VR7-g7']
        self.step.genInfo("self.vra7_g7 = %s " % self.vra7_g7)
        self.vra7g2, self.vra7g2_zero = self.sp1.SPNetwork(self.tb_params['VR7-g2'])
        self.vra7g2_with_zero = self.vra7g2_zero + '/24'
        self.vra7g3, self.vra7g3_zero = self.sp1.SPNetwork(self.tb_params['VR7-g3'])
        self.vra7g3_with_zero = self.vra7g3_zero + '/24'
        self.vra7g4, self.vra7g4_zero = self.sp1.SPNetwork(self.tb_params['VR7-g4'])
        self.vra7g4_with_zero = self.vra7g4_zero + '/24'
        self.vra7g5, self.vra7g5_zero = self.sp1.SPNetwork(self.tb_params['VR7-g5'])
        self.vra7g5_with_zero = self.vra7g5_zero + '/24'
        self.vra7g6, self.vra7g6_zero = self.sp1.SPNetwork(self.tb_params['VR7-g6'])
        self.vra7g6_with_zero = self.vra7g6_zero + '/24'
        self.vra7g7, self.vra7g7_zero = self.sp1.SPNetwork(self.tb_params['VR7-g7'])
        self.vra7g7_with_zero = self.vra7g7_zero + '/24'

        self.step.genInfo("self.vra7g2: %s, self.vra7g2_zero: %s, self.vra7g2_with_zero: %s" % (
        self.vra7g2, self.vra7g2_zero, self.vra7g2_with_zero))
        self.step.genInfo("self.vra7g3: %s, self.vra7g3_zero: %s, self.vra7g3_with_zero: %s" % (
        self.vra7g3, self.vra7g3_zero, self.vra7g3_with_zero))
        self.step.genInfo("self.vra7g4: %s, self.vra7g4_zero: %s, self.vra7g4_with_zero: %s" % (
        self.vra7g4, self.vra7g4_zero, self.vra7g4_with_zero))
        self.step.genInfo("self.vra7g5: %s, self.vra7g5_zero: %s, self.vra7g5_with_zero: %s" % (
        self.vra7g5, self.vra7g5_zero, self.vra7g5_with_zero))
        self.step.genInfo("self.vra7g6: %s, self.vra7g6_zero: %s, self.vra7g6_with_zero: %s" % (
        self.vra7g6, self.vra7g6_zero, self.vra7g6_with_zero))
        self.step.genInfo("self.vra7g7: %s, self.vra7g7_zero: %s, self.vra7g7_with_zero: %s" % (
        self.vra7g7, self.vra7g7_zero, self.vra7g7_with_zero))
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
        self.vrc16_g4 = self.tb_params['VR16-g4']
        self.step.genInfo("self.vrc16_g4 = %s " % self.vrc16_g4)
        self.vrc16g2, self.vrc16g2_zero = self.sp1.SPNetwork(self.tb_params['VR16-g2'])
        self.vrc16g2_with_zero = self.vrc16g2_zero + '/24'
        self.vrc16g3, self.vrc16g3_zero = self.sp1.SPNetwork(self.tb_params['VR16-g3'])
        self.vrc16g3_with_zero = self.vrc16g3_zero + '/24'
        self.vrc16g4, self.vrc16g4_zero = self.sp1.SPNetwork(self.tb_params['VR16-g4'])
        self.vrc16g4_with_zero = self.vrc16g4_zero + '/24'
        self.step.genInfo("self.vrc16g2: %s, self.vrc16g2_zero: %s, self.vrc16g2_with_zero: %s" % (
        self.vrc16g2, self.vrc16g2_zero, self.vrc16g2_with_zero))
        self.step.genInfo("self.vrc16g3: %s, self.vrc16g3_zero: %s, self.vrc16g3_with_zero: %s" % (
        self.vrc16g3, self.vrc16g3_zero, self.vrc16g3_with_zero))
        self.step.genInfo("self.vrc16g4: %s, self.vrc16g4_zero: %s, self.vrc16g4_with_zero: %s" % (
        self.vrc16g4, self.vrc16g4_zero, self.vrc16g4_with_zero))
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

        self.tga3Eth1_with_32 = "%s/32" % self.tga3_eth1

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
        self.static4 = (lab_credentials.get('ip_0014'))
        self.static4_32 = self.static4 + '/32'
        self.vr4static = (lab_credentials.get('ip_0016'))
        self.vr4static_32 = self.vr4static + '/32'
        self.vr7static = (lab_credentials.get('ip_0019'))
        self.vr7static_32 = self.vr7static + '/32'
        self.vr7static2 = (lab_credentials.get('ip_0032'))
        self.vr7static2_32 = self.vr7static2 + '/32'
        self.vr2static = (lab_credentials.get('ip_0014'))
        self.vr2static_32 = self.vr2static + '/32'
        self.vr2static2 = (lab_credentials.get('ip_0027'))
        self.vr2static2_32 = self.vr2static2 + '/32'
        self.vr15static = (lab_credentials.get('ip_0024'))
        self.vr15static_32 = self.vr15static + '/32'
        self.vr15static2 = (lab_credentials.get('ip_0033'))
        self.vr15static2_32 = self.vr15static2 + '/32'

        self.vr6static = (lab_credentials.get('ip_0018'))
        self.vr6static_32 = self.vr6static + '/32'
        self.vr6static2 = (lab_credentials.get('ip_0031'))
        self.vr6static2_32 = self.vr6static2 + '/32'
        self.vr6static3 = (lab_credentials.get('ip_0028'))
        self.vr6static3_32 = self.vr6static3 + '/32'
        self.vr6static4 = (lab_credentials.get('ip_0029'))
        self.vr6static4_32 = self.vr6static4 + '/32'
        self.vr6static5 = (lab_credentials.get('ip_0030'))
        self.vr6static5_32 = self.vr6static5 + '/32'
        self.vr16static = (lab_credentials.get('ip_0025'))
        self.vr16static_32 = self.vr16static + '/32'
        self.vr16static2 = (lab_credentials.get('ip_0034'))
        self.vr16static2_32 = self.vr16static2 + '/32'

        self.sp1lo0 = (lab_credentials.get('ip_3080'))
        self.sp1lo0_32 = self.sp1lo0 + '/32'
        self.vr2lo0 = (lab_credentials.get('ip_3081'))
        self.vr2lo0_32 = self.vr2lo0 + '/32'
        self.vr4lo0 = (lab_credentials.get('ip_3082'))
        self.vr4lo0_32 = self.vr4lo0 + '/32'
        self.vr6lo0 = (lab_credentials.get('ip_3083'))
        self.vr6lo0_32 = self.vr6lo0 + '/32'
        self.vr7lo0 = (lab_credentials.get('ip_3084'))
        self.vr7lo0_32 = self.vr7lo0 + '/32'
        self.vr8lo0 = (lab_credentials.get('ip_3085'))
        self.vr8lo0_32 = self.vr8lo0 + '/32'
        self.vr15lo0 = (lab_credentials.get('ip_3086'))
        self.vr15lo0_32 = self.vr15lo0 + '/32'
        self.vr16lo0 = (lab_credentials.get('ip_3087'))
        self.vr16lo0_32 = self.vr16lo0 + '/32'

        self.spip1 = self.sps[0]["mgmt_addr"]
        self.spip2 = self.sps[1]["mgmt_addr"]
        self.appName = "bgpreg-ecva"

        self.vr6ospfId = (lab_credentials.get('ip_2645'))
        self.vr2ospfId = (lab_credentials.get('ip_2643'))
        self.vr4ospfId = (lab_credentials.get('ip_2644'))
        self.vr7ospfId = (lab_credentials.get('ip_2646'))
        self.vr8ospfId = (lab_credentials.get('ip_2647'))
        self.vr15ospfId = (lab_credentials.get('ip_2648'))
        self.vr16ospfId = (lab_credentials.get('ip_2649'))

        self.peer_type_keyword = 'branch' if not self.beyond_821x else ''

        self.init()

        self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.sp2.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])

    def BuildOverlay(self):
        self.__buildOverlay()

    def __CleanupVRs(self, vr_names):
        for num, name in enumerate(vr_names):
            self.step.genInfo(" Clean up %s config if there is bgp or ospf config. " % name)
            self.vrs[num]['vr_sess'].execute("enable", timeout=180)
            self.vrs[num]['vr_sess'].execute("terminal length 0", timeout=180)
            vr_bgp_as = 0
            ret_bgp = self.vrs[num]['vr_sess'].execute("sh run | include router bgp", timeout=180)
            if ret_bgp:
                vr_bgp_as = re.findall(r'router bgp\s+(\d+)', ret_bgp, re.M)[0]
                logging.info('%s Running BGP AS: %s' % (name, vr_bgp_as))
            vr_ospf_id = 0
            ret_ospf = self.vrs[num]['vr_sess'].execute("sh run | include router ospf", timeout=180)
            if ret_ospf:
                vr_ospf_id = re.findall(r'router ospf\s+(\d+)', ret_ospf, re.M)[0]
                logging.info('%s Running OSPF Process ID: %s' % (name, vr_ospf_id))
            if int(vr_bgp_as) != 0 or int(vr_ospf_id) != 0:
                self.vrs[num]['vr_sess'].execute("conf t", timeout=180)
                if vr_bgp_as != 0:
                    self.vrs[num]['vr_sess'].execute("no router bgp %s" % vr_bgp_as, timeout=180)
                if vr_ospf_id != 0:
                    self.vrs[num]['vr_sess'].execute("no router ospf %s" % vr_ospf_id, timeout=180)
                self.vrs[num]['vr_sess'].execute("end", timeout=180)
                self.vrs[num]['vr_sess'].execute("write", timeout=180)

    def BGPMultiHop_VR2_ibgp(self):
        self.step.genStep(" Login VR2")
        self.vr_names = ["VR2"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr2 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def BGPMultiHop_VR6_VR2(self):
        self.step.genStep(" Login VR6, VR2")
        self.vr_names = ["VR6", "VR2"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr2 = OSPF_VR_lib()
        self.vr6 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def BGPMultiHop_VR2_VR7(self):
        self.step.genStep(" Login VR2, VR7")
        self.vr_names = ["VR2", "VR7"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr2 = OSPF_VR_lib()
        self.vr7 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def BGPMultiHop_VR6_VR2_VR5(self):
        self.step.genStep(" Login VR6, VR2, VR5")
        self.vr_names = ["VR6", "VR2", "VR5"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr6 = OSPF_VR_lib()
        self.vr2 = OSPF_VR_lib()
        self.vr5 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def BGPMultiHop_VR6_VR2_VR7_VR16(self):
        self.step.genStep(" Login VR6, VR2, VR7, VR16")
        self.vr_names = ["VR6", "VR2", "VR7", "VR16"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr6 = OSPF_VR_lib()
        self.vr2 = OSPF_VR_lib()
        self.vr7 = OSPF_VR_lib()
        self.vr16 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def BGPMultiHop_VR6_VR2_VR7_VR16_VR4(self):
        self.step.genStep(" Login VR6, VR2, VR7, VR16, VR4")
        self.vr_names = ["VR6", "VR2", "VR7", "VR16", "VR4"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr6 = OSPF_VR_lib()
        self.vr2 = OSPF_VR_lib()
        self.vr7 = OSPF_VR_lib()
        self.vr16 = OSPF_VR_lib()
        self.vr4 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def BGPMultiHop_VR6_VR2_VR4(self):
        self.step.genStep(" Login VR6, VR2, VR4")
        self.vr_names = ["VR6", "VR2", "VR4"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr2 = OSPF_VR_lib()
        self.vr6 = OSPF_VR_lib()
        self.vr4 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def BGPMultiHop_VR6_VR2_VR4_smallMetric(self):
        self.step.genStep(" Login VR6, VR2, VR4")
        self.vr_names = ["VR6", "VR2", "VR4"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr2 = OSPF_VR_lib()
        self.vr6 = OSPF_VR_lib()
        self.vr4 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def VR6_config_2_static_to_SP1(self):
        self.step.genStep(" VR6 config 2 routes to reach %s, one through VR2, one through VR4 ." % self.vra2g4_zero)
        self.vr2cli = [
            "config t",
            (("ip route %s 255.255.255.0 %s")) % (self.vra2g2_zero, self.vra2_g4),
            (("ip route %s 255.255.255.0 %s ")) % (self.vra2g2_zero, self.vra4_g5),
            "exit"
        ]
        for x in self.vr2cli:
            self.out1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)

    def BGPMultiHop_VR6_VR2_VR7(self):
        self.step.genStep(" Login VR6, VR2, VR7")
        self.vr_names = ["VR6", "VR2", "VR7"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr6 = OSPF_VR_lib()
        self.vr2 = OSPF_VR_lib()
        self.vr7 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def BGPMultiHop_VR6_VR2_VR4_VR7(self):
        self.step.genStep(" Login VR6, VR2, VR4, VR7")
        self.vr_names = ["VR6", "VR2", "VR4", "VR7"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr2 = OSPF_VR_lib()
        self.vr6 = OSPF_VR_lib()
        self.vr4 = OSPF_VR_lib()
        self.vr7 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def original_AD_values(self):
        self.sp1.resetAdminDistance()
        self.sp2.resetAdminDistance()
        self.sp1.resetSystemRedistribution(set_sp=0)
        self.sp2.resetSystemRedistribution(set_sp=1)

    def config_VR2_SP1Lan0_ibgp(self):
        self.vr2cli = [
            "config t",
            "router bgp 120",
            "bgp router-id %s" % self.vra2routerid,
            "neighbor %s remote-as 120" % self.sp1_lan0,
            "neighbor %s soft-reconfiguration inbound" % self.sp1_lan0,
            "exit",
            "exit"
        ]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'bgp disable',
            'ospf disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vra2_g2, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra2_g2, 0)

        self.step.genStep("Verify SP1 Lan0, VRA2 iBGP is established ")
        bgpup = self.sp1.verifyBGPPeerState(self.vra2_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Lan0 ibgp with VRA2 is UP.')
        else:
            self.step.genInfo('== SP1 Lan0 ibgp with VRA2 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR2_SP1Lan0_ibgp_loopback(self):
        self.step.genInfo("Create loopback interface in SP1")
        self.ospfc = [(('interface lo0 virtual loopback ipaddress %s netmask 255.255.255.255')) % self.sp1lo0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configStaticRouteOnSP(self.vr2lo0_32, self.vra2_g2, 'disable', 'disable', 'disable', 8, 0)

        self.step.genInfo(" Create loopback interface in VR2.")
        self.vr2cli = [
            "config t",
            (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.sp1_lan0),
            "interface loopback 0",
            (("ip address %s 255.255.255.255")) % self.vr2lo0,
            "end"
        ]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = [
            "config t",
            "router bgp 120",
            "bgp router-id %s" % self.vra2routerid,
            "neighbor %s remote-as 120" % self.sp1lo0,
            "neigh %s update-source loopback 0" % self.sp1lo0,
            "neighbor %s soft-reconfiguration inbound" % self.sp1lo0,
            "end"
        ]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'bgp disable',
            'ospf disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vr2lo0, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr2lo0, 0)

        self.step.genStep("Verify SP1 loopback 0, VRA2 loopback 0 iBGP is established ")
        bgpup = self.sp1.verifyBGPPeerState(self.vr2lo0)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Loopback 0 ibgp with VRA2 loopback 0 is UP.')
        else:
            self.step.genInfo('== SP1 Loopback0 ibgp with VRA2 loopback 0 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR5_SP1Wan2_ebgp(self):
        self.vr2cli = ["config t", "router bgp 200", "bgp router-id %s" % self.vra5routerid,
                       "neighbor %s remote-as 120" % self.sp1_wan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_wan2, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'bgp disable',
            'ospf disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 200 %s' % (self.vra5_g3, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra5_g3, 0)

        self.step.genStep("Verify SP1 Wan2, VRA5 EBGP is established ")
        bgpup = self.sp1.verifyBGPPeerState(self.vra5_g3)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Wan2 ebgp with VRA5 is UP.')
        else:
            self.step.genInfo('== SP1 Wan2 ebgp with VRA5 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR5_SP1Wan2_ebgp_1(self):
        self.vr2cli = ["config t", "router bgp 200", "bgp router-id %s" % self.vra5routerid,
                       "neighbor %s remote-as 120" % self.sp1_wan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_wan2, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'ospf disable',
            'bgp disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 200 %s' % (self.vra5_g3, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        self.sp1.config_SP_OSPF(self.ospfc,)
        self.sp1.configRouteMapOnSP(self.vra5_g3, 0)

        self.step.genStep("Verify SP1 Wan2, VRA5 EBGP is established ")
        bgpup = self.sp1.verifyBGPPeerState(self.vra5_g3)
        if bgpup == 1:
            self.step.genInfo(' == SP1 Wan2 ebgp with VRA5 is UP.')
        else:
            self.step.genInfo('== SP1 Wan2 ebgp with VRA5 is NOT up. ==')
            assert_equal(bgpup, '1')

    def config_VR6_SP1Lan0_ibgp_loopback(self):
        self.step.genInfo(" Create loopback interface in SP1")
        self.ospfc = [(('interface lo0 virtual loopback ipaddress %s netmask 255.255.255.255')) % self.sp1lo0]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genInfo(" SP1 config mgmt route to reach VR6 loopback. ")
        self.ospfc = [(('ip route %s 255.255.255.255 %s lan0')) % (self.vr6lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genInfo((" VR6 config static route to SPlo0 " + lab_credentials.get('ip_3080')))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.vra2_g4), "exit"]
        # self.vr2cli = ["config t", "ip route <redacted-ip> 255.255.255.255 <redacted-ip>",  "exit"]
        for x in self.vr2cli:
            self.r = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r)

        self.step.genInfo(" VR6 config static route to 10.21.65")
        self.vr2cli = ["config t", (("ip route %s 255.255.255.0 %s")) % (self.vra2g2_zero, self.vra2_g4), "exit"]
        # self.vr2cli = ["config t", "ip route <redacted-ip> 255.255.255.255 <redacted-ip>",  "exit"]
        for x in self.vr2cli:
            self.r = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r)

        self.step.genInfo(" Create loopback interface in VR6.")
        self.vr2cli = ["config t", "interface loopback 0", (("ip address %s 255.255.255.255")) % self.vr6lo0, "exit",
                       "exit"]
        for x in self.vr2cli:
            self.r = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r)

        self.vr2cli = ["config t", ("access-list 20 deny host " + lab_credentials.get('ip_0515')), ("access list 20 deny " + lab_credentials.get('ip_0449') + (" 0.0.255.255")),
                       ("access list 20 deny " + lab_credentials.get('ip_2882') + (" 0.255.255.255")), "access list 20 permit any",
                       "route-map nomgmt permit 10", "match ip address 20", "exit", "exit"]
        for x in self.vr2cli:
            self.r = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r)

        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra6routerid,
                       "neighbor %s remote-as 120" % self.sp1lo0, "neigh %s update-source loopback 0" % self.sp1lo0,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1lo0, "exit", "exit"]
        for x in self.vr2cli:
            self.r = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r)

        self.ospfc = [
            'bgp disable',
            'ospf disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vr6lo0, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vr6lo0)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr6lo0, 0)

        # self.step.genInfo(" SP1 config static route to self.vra6_g5.")
        # self.sp1.configStaticRouteOnSP(self.vra6g5_with_zero, self.vra2_g2, 'disable', 'disable', 'disable', 6, 0)

        self.flag1 = 0
        for x in range(10):
            if self.flag1 == 0:
                time.sleep(15)
                self.step.genStep("Verify SP1 loopback 0, VRA2 loopback 0 iBGP is established ")
                bgpup = self.sp1.verifyBGPPeerState(self.vr6lo0)
                if bgpup == 1:
                    self.step.genInfo(' == SP1 Loopback 0 ibgp with VRA6 loopback 0 is UP.')
                    self.flag1 = 1
                    break
                else:
                    self.step.genInfo('== SP1 Loopback0 ibgp with VRA6 loopback 0 is NOT up. ==')
            else:
                break
        if self.flag1 == 0:
            self.step.genInfo('== SP1 Loopback0 ibgp with VRA6 loopback 0 is NOT up. ==')
            raise AssertionError(' == SP1 Loopback0 ibgp with VRA6 loopback 0 is NOT up. ==')

    def config_VR2_static_to_VR6_SP1_loopback(self):
        self.step.genInfo(" Create static route to reach VR6 loopback in VR2.")
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6lo0, self.vra6_g5), "exit"]
        for x in self.vr2cli:
            self.r1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r1)

        self.step.genInfo(" Create static route to reach SP1 loopback in VR2.")
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.sp1_lan0), "exit"]
        for x in self.vr2cli:
            self.r2 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r2)

    def config_SP1_static_to_VR6(self, routea):
        # self.vr2cli = ["show version"]
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6lo0, self.vra6_g5), "exit"]
        for x in self.vr2cli:
            self.r1 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r1)

        self.step.genInfo(" Create static route to reach SP1 loopback in VR2.")
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.sp1_lan0), "exit"]
        for x in self.vr2cli:
            self.r2 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r2)

    def config_VR2_static_to_tga3Eth1(self):
        self.vr2cli = ["config t", (("ip route %s 255.255.255.0 %s")) % (self.tga3_eth1_zero, self.vra6_g5), "exit"]
        for x in self.vr2cli:
            self.r2 = self.vrs[1]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.r2)

    def config_VR4_ebgp_VR6(self):
        self.step.genInfo(" Config bgp in VR4.")
        self.vr2cli = ["config t", "router bgp 1000", "bgp router-id %s" % self.vra4routerid,
                       "neighbor %s remote-as 120" % self.vra6_g6, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.step.genInfo(" Config bgp in VR6.")
        self.vr2cli = ["config t", "router bgp 120", "neighbor %s remote-as 1000" % self.vra4_g5,
                       "neighbor %s soft-reconfiguration inbound" % self.vra4_g5, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        count = 0
        while count < 20:
            time.sleep(5)
            vrb11out = self.vrs[2]['vr_sess'].execute("show ip bgp neighbor %s" % self.vra6_g6)
            bgpstatus = self.vrlib.ShowIpBgpNeighbor(vrb11out, self.vra6_g6)
            if bgpstatus == "yes":
                break
            else:
                count = count + 1
        if bgpstatus == "no":
            self.step.genInfo(" BGP neighbor %s is not established. " % self.vra6_g6)
            raise AssertionError(" BGP neighbor %s is not established. " % self.vra6_g6)

    def config_VR6_ebgp_VR7(self):
        self.step.genInfo(" Config bgp in VR7.")
        self.vr2cli = [
            "config t",
            "router bgp 2000",
            "bgp router-id %s" % self.vra7routerid,
            "neighbor %s remote-as 120" % self.vra6_g4,
            "neighbor %s soft-reconfiguration inbound" % self.vra6_g4,
            "exit",
            "exit"
        ]
        for x in self.vr2cli:
            self.vrs[3]['vr_sess'].execute(x, timeout=180)

        self.step.genInfo(" Config bgp in VR6.")
        self.vr2cli = ["config t", "router bgp 120", "neighbor %s remote-as 2000" % self.vra7_g4,
                       "neighbor %s soft-reconfiguration inbound" % self.vra7_g4, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        count = 0
        while count < 20:
            time.sleep(5)
            vrb11out = self.vrs[3]['vr_sess'].execute("show ip bgp neighbor %s" % self.vra6_g4)
            bgpstatus = self.vrlib.ShowIpBgpNeighbor(vrb11out, self.vra6_g4)
            if bgpstatus == "yes":
                break
            else:
                count = count + 1
        if bgpstatus == "no":
            self.step.genInfo(" BGP neighbor %s is not established. " % self.vra6_g4)
            raise AssertionError(" BGP neighbor %s is not established. " % self.vra6_g4)

    def VR6_redisStatic_to_SP1(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0018') + "/32 in VR6. Route-map redistribute to SP1."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6static, self.tga3_eth1),
                       ("ip prefix-list 1116 permit " + lab_credentials.get('ip_0018') + "/32"), "route-map 1116", "match ip address prefix-list 1116",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6static2, self.vra2_g4),
                       ("ip prefix-list 1116 permit " + lab_credentials.get('ip_0018') + "/32"), "route-map 1116", "match ip address prefix-list 1116",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        # self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map 1116 out" % self.vra4_g5,  "redistribute static", "exit", "exit"]
        self.vr2cli = ["config t", "router bgp 120", "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def VR6_redisStatic_to_SP1_30(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0018') + "/32 in VR6. Route-map redistribute to SP1."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6static, self.tga3_eth1),
                       ("ip prefix-list 1116 permit " + lab_credentials.get('ip_0018') + "/32"), "route-map 1116", "match ip address prefix-list 1116",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6static2, self.vra2_g4),
                       ("ip prefix-list 1116 permit " + lab_credentials.get('ip_0018') + "/32"), "route-map 1116", "match ip address prefix-list 1116",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        # self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map 1116 out" % self.vra4_g5,  "redistribute static", "exit", "exit"]
        self.vr2cli = ["config t", "router bgp 120", "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def VR6_redis_Static_to_SP1_loopback(self):
        '''
        self.step.genInfo(" Config <redacted-ip>/32 in VR6. Route-map redistribute to SP1.")
        self.vr2cli = ["config t", "ip route %s 255.255.255.255 %s" % (self.vr6static, self.tga3_eth1), "ip prefix-list 1116 permit <redacted-ip>/32", "route-map 1116", "match ip address prefix-list 1116", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "ip route %s 255.255.255.255 %s" % (self.vr6static2, self.tga3_eth1), "ip prefix-list 1116 permit <redacted-ip>/32", "route-map 1116", "match ip address prefix-list 1116", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)
        '''
        self.vr2cli = ["config t", "router bgp 120", "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def VR6_redisStatic_to_SP1_loopback(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0018') + "/32 in VR6. Route-map redistribute to SP1."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6static, self.tga3_eth1),
                       ("ip prefix-list 1116 permit " + lab_credentials.get('ip_0018') + "/32"), "route-map 1116", "match ip address prefix-list 1116",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map 1116 out" % self.sp1lo0,
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def VR6_redis_Connect_Static_to_SP1_loopback(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0018') + "/32 in VR6. Route-map redistribute to SP1."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6static, self.tga3_eth1),
                       ("ip prefix-list 1116 permit " + lab_credentials.get('ip_0018') + "/32"), "route-map 1116", "match ip address prefix-list 1116",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", ("access-list 20 deny host " + lab_credentials.get('ip_0515')), ("access-list 20 deny " + lab_credentials.get('ip_0449') + (" 0.0.255.255")),
                       ("access-list 20 deny " + lab_credentials.get('ip_2882') + (" 0.255.255.255")), "access-list 20 permit any", "exit"]
        for x in self.vr2cli:
            self.a1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.a1)

        self.vr2cli = ["config t", "route-map nomgmt permit 10", "match ip address 20", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 120", "eighbor %s route-map nomgmt out" % self.sp1lo0,
                       "neighbor %s distribute-list 20 out" % self.sp1lo0, "redistribute connect",
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def VR6_redis_Connect_Static_to_SP1(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0018') + "/32 in VR6. Route-map redistribute to SP1."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6static, self.tga3_eth1),
                       ("ip prefix-list 1116 permit " + lab_credentials.get('ip_0018') + "/32"), "route-map 1116", "match ip address prefix-list 1116",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", ("access-list 20 deny host " + lab_credentials.get('ip_0515')), ("access-list 20 deny " + lab_credentials.get('ip_0449') + (" 0.0.255.255")),
                       ("access-list 20 deny " + lab_credentials.get('ip_2882') + (" 0.255.255.255")), "access-list 20 permit any", "exit"]
        for x in self.vr2cli:
            self.a1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.a1)

        self.vr2cli = ["config t", "route-map nomgmt permit 10", "match ip address 20", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map nomgmt out" % self.sp1_lan0,
                       "neighbor %s distribute-list 20 out" % self.sp1_lan0, "redistribute connect",
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def VR6_redis_Connect_to_SP1(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0018') + "/32 in VR6. Route-map redistribute to SP1."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6static, self.tga3_eth1),
                       ("ip prefix-list 1116 permit " + lab_credentials.get('ip_0018') + "/32"), "route-map 1116", "match ip address prefix-list 1116",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", ("access-list 20 deny host " + lab_credentials.get('ip_0515')), ("access-list 20 deny " + lab_credentials.get('ip_0449') + (" 0.0.255.255")),
                       ("access-list 20 deny " + lab_credentials.get('ip_2882') + (" 0.255.255.255")), "access-list 20 permit any", "exit"]
        for x in self.vr2cli:
            self.a1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.a1)

        self.vr2cli = ["config t", "route-map nomgmt permit 10", "match ip address 20", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map nomgmt out" % self.sp1_lan0,
                       "neighbor %s distribute-list 20 out" % self.sp1_lan0, "redistribute connect", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def VR6_redis_Connect_to_SP1_loopback(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0018') + "/32 in VR6. Route-map redistribute to SP1."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr6static, self.tga3_eth1),
                       ("ip prefix-list 1116 permit " + lab_credentials.get('ip_0018') + "/32"), "route-map 1116", "match ip address prefix-list 1116",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", ("access-list 20 deny host " + lab_credentials.get('ip_0515')), ("access-list 20 deny " + lab_credentials.get('ip_0449') + (" 0.0.255.255")),
                       ("access-list 20 deny " + lab_credentials.get('ip_2882') + (" 0.255.255.255")), "access-list 20 permit any", "exit"]
        for x in self.vr2cli:
            self.a1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.a1)

        self.vr2cli = ["config t", "route-map nomgmt permit 10", "match ip address 20", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map nomgmt out" % self.sp1lo0,
                       "neighbor %s distribute-list 20 out" % self.sp1lo0, "redistribute connect", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def VR4_redisStatic_to_VR6(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0016') + "/32 in VR4. Route-map redistribute to VR6."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr4static, self.tga2_eth1),
                       ("ip prefix-list 1114 permit " + lab_credentials.get('ip_0016') + "/32"), "route-map 1114", "match ip address prefix-list 1114",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 1000", "neighbor %s route-map 1114 out" % self.vra4_g5,
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

    def VR7_redisStatic_to_VR6(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0019') + "/32 in VR7. Route-map redistribute to VR6."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr7static, self.tga4_eth1),
                       ("ip prefix-list 1117 permit " + lab_credentials.get('ip_0019') + "/32"), "route-map 1117", "match ip address prefix-list 1117",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[3]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 2000", "neighbor %s route-map 1117 out" % self.vra6_g4,
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[3]['vr_sess'].execute(x, timeout=180)

    def config_SP1_mgmtRoute_to_VR6g5(self):
        self.ospfc = [(('ip route %s /24  %s lan0 1 0.0.0.0')) % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

    def config_SP1_mgmtRoute_to_VR16g4(self):
        self.ospfc = [(('ip route %s /24  %s lan2 1 0.0.0.0')) % (self.vrc16g4_zero, self.vra7_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

    def config_SP1_mgmtRoute_to_VR6Loopback(self):
        self.ospfc = [(('ip route %s /32  %s lan0 1 0.0.0.0')) % (self.vr6lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

    def config_SP1_staticRoute_toReach_rouet_nexthop(self, route1, nh1):
        self.sp1.configStaticRouteOnSP(route1, nh1, 'enable', 'enable', 'enable', 4, 0)

    def config_VR6_static_to_SP1_Lan0(self):
        self.vr2cli = ["config t", (("ip route %s 255.255.255.0 %s")) % (self.lan0_zero, self.vra2_g4), "exit"]
        for x in self.vr2cli:
            self.p1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.p1)

    def config_VR2_staticRoutes(self):
        self.vr2cli = ["config t", ("ip route " + lab_credentials.get('ip_0014') + (" 255.255.255.255 %s")) % self.tga1_eth1, "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def VR2_redistribute_connect_static_SP1(self):
        self.vr2cli = ["config t", "router bgp 120", "redistribute static", "redistribute connect", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def VR2_redistribute_static_SP1(self):
        self.vr2cli = ["config t", "router bgp 120", "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def config_VR6_SP1Lan0_ibgp(self):
        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra6routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan0,
                       "neigh %s soft-reconfiguration inbound" % self.sp1_lan0, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'ospf disable',
            'bgp disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vra6_g5, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vra6_g5)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra6_g5, 0)

        time.sleep(40)
        self.step.genStep("Verify SP1 Lan0, VRA6 iBGP is established ")
        for x in range(5):
            time.sleep(10)
            bgpup = self.sp1.verifyBGPPeerState(self.vra6_g5)
            if bgpup == 1:
                self.step.genInfo(' == SP1 Lan0 ibgp with VRA6 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan0 ibgp with VRA6 is NOT up. ==')
                assert_equal(bgpup, '1')

    def config_VR6_SP1Lan0_ibgp_1(self):
        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra6routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan0,
                       "neigh %s soft-reconfiguration inbound" % self.sp1_lan0, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'ospf disable',
            'bgp disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vra6_g5, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vra6_g5)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra6_g5, 0)

        time.sleep(40)
        self.step.genStep("Verify SP1 Lan0, VRA6 iBGP is established ")
        for x in range(5):
            time.sleep(5)
            bgpup = self.sp1.verifyBGPPeerState(self.vra6_g5)
            if bgpup == 1:
                self.step.genInfo(' == SP1 Lan0 ibgp with VRA6 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan0 ibgp with VRA6 is NOT up. ==')
                # assert_equal(bgpup, '1')
        return bgpup

    def chk_VR6_SP1Lan0_bgp(self):
        time.sleep(40)
        self.step.genStep("Verify SP1 Lan0, VRA6 iBGP is established ")
        for x in range(5):
            time.sleep(10)
            bgpup = self.sp1.verifyBGPPeerState(self.vra6_g5)
            if bgpup == 1:
                self.step.genInfo(' == SP1 Lan0 ibgp with VRA6 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan0 ibgp with VRA6 is NOT up. ==')
                # assert_equal(bgpup, '1')
        return bgpup

    def config_VR6_SP1Lan0_ibgp_reg(self):
        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra6routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan0,
                       "neigh %s soft-reconfiguration inbound" % self.sp1_lan0, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'bgp disable',
            'ospf disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vra6_g5, self.peer_type_keyword),
            'bgp enable',
            'ospf enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vra6_g5)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra6_g5, 0)

        time.sleep(40)
        self.step.genStep("Verify SP1 Lan0, VRA6 iBGP is established ")
        for x in range(5):
            time.sleep(10)
            bgpup = self.sp1.verifyBGPPeerState(self.vra6_g5)
            if bgpup == 1:
                self.step.genInfo(' == SP1 Lan0 ibgp with VRA6 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan0 ibgp with VRA6 is NOT up. ==')
            assert_equal(bgpup, '1')
        return bgpup

    def SP1_has_subnetRoute_fromVR(self, route1):
        flag1 = self.sp1.Show_Subnet_Dump(route1, 1)
        if flag1 == 1:
            self.step.genInfo(" Found %s in SP1 subnet route table, it is correct. " % route1)
        else:
            self.step.genInfo(" Not find %s in SP1 subnet route table. " % route1)
        assert_equal(flag1, 1)

    def SP1_has_THE_route(self, route1):
        flag1 = self.sp1.Show_Subnet_Dump(route1, 1)
        if flag1 == 1:
            self.step.genInfo(" Found %s in SP1 subnet route table, it is correct. " % route1)
        else:
            self.step.genInfo(" Not find %s in SP1 subnet route table. " % route1)
        assert_equal(flag1, 1)

    def SP1_has_NO_THE_route(self, routeNO):
        flag1 = self.sp1.Show_Subnet_Dump(routeNO, 0)
        if flag1 == 0:
            self.step.genInfo(" Not find %s in SP1 subnet route table, it is correct. " % routeNO)
        else:
            self.step.genInfo(" Still found %s in SP1 subnet route table. " % routeNO)
        assert_equal(flag1, 0)

    def SP2_has_THE_route(self, route1):
        flag2 = self.sp2.Show_Subnet_Dump(route1, 1)
        if flag2 == 1:
            self.step.genInfo(" Found %s in SP2 subnet route table, it is correct. " % route1)
        else:
            self.step.genInfo(" Not find %s in SP2 subnet route table. " % route1)
        assert_equal(flag2, 1)

    def SP2_has_NO_THE_route(self, routeNO):
        flag2 = self.sp2.Show_Subnet_Dump(routeNO, 0)
        if flag2 == 0:
            self.step.genInfo(" Not find %s in SP1 subnet route table, it is correct. " % routeNO)
        else:
            self.step.genInfo(" Still found %s in SP1 subnet route table. " % routeNO)
        assert_equal(flag2, 0)

    def verify_route_status_in_SP(self, sp_idx=0, exp_route='', exp_state='UP'):
        time.sleep(10)
        self.step.genStep('Check and verify expected route [%s] state should be: %s' % (exp_route, exp_state))
        exp_cmd = "sc internal query get - /cn/tunneld/subnet/state/all | grep '%s'" % exp_route
        act_state = ''
        applianceCliToShell(self.spsessions[sp_idx])
        for num in range(1, 21):
            ret_output = self.spsessions[sp_idx].execute(exp_cmd)
            self.step.genInfo('Loop: %s, ret_output: %s' % (num, ret_output))
            if str(exp_state) in str(ret_output):
                act_state = exp_state
                break
            else:
                time.sleep(15)
        applianceShellToCli(self.spsessions[sp_idx])
        sp_str = 'SP2' if sp_idx == 1 else 'SP1'
        if str(act_state) == str(exp_state):
            self.step.genInfo("%s route in %s is %s, correct. " % (exp_route, sp_str, exp_state))
        else:
            self.step.genInfo("%s route in %s is not %s, not correct." % (exp_route, sp_str, exp_state))
        assert_equal(str(act_state), str(exp_state))

    def verify_route_nexthop_resolved_in_SP(self, sp_idx=0, exp_route='', exp_nh=''):
        self.step.genStep('Check and verify expected route [%s nexthop %s] is resolved.' % (exp_route, exp_nh))
        exp_cmd = "sc internal query get - /cn/tunneld/subnet/state/all | grep '%s'" % exp_route
        nh_resolved = 0
        nh_resolved_str_1 = "nexthop_%s" % exp_nh
        nh_resolved_str_2 = "resolved nexthop %s" % exp_nh
        nh_resolved_str_3 = exp_nh
        applianceCliToShell(self.spsessions[sp_idx])
        for num in range(1, 21):
            ret_output = self.spsessions[sp_idx].execute(exp_cmd)
            self.step.genInfo('Loop: %s, ret_output: %s' % (num, ret_output))
            if str(nh_resolved_str_1) in str(ret_output) or str(nh_resolved_str_2) in str(ret_output) or str(nh_resolved_str_3) in str(ret_output):
                nh_resolved = 1
                break
            else:
                time.sleep(15)
        applianceShellToCli(self.spsessions[sp_idx])
        sp_str = 'SP2' if sp_idx == 1 else 'SP1'
        if nh_resolved == 1:
            self.step.genInfo("%s route next hop %s in %s is resolved, correct." % (exp_route, exp_nh, sp_str))
        else:
            self.step.genInfo("%s route next hop %s in %s is not resolved, not correct." % (exp_route, exp_nh, sp_str))
        assert_equal(nh_resolved, 1)

    def Remote_route_UP_in_SP1(self, route1):
        # time.sleep(10)
        # self.sp1flag1 = 0
        # self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
        # # self.step.genInfo(json.dumps(self.route1, indent=4))
        # self.route2 = self.route1.split('\n')
        # # self.step.genInfo(json.dumps(self.route2, indent=4))
        # self.route3 = []
        # for x in self.route2:
        #     a1 = x.replace('\r', '')
        #     self.route3.append(a1)
        # # self.step.genInfo(json.dumps(self.route3, indent=4))
        # for x in self.route3:
        #     self.m = re.search(r'%s' % route1, x)
        #     if self.m is not None:
        #         self.route4 = x.split('|')
        #         self.step.genInfo(" =========================================== ")
        #         # self.step.genInfo(json.dumps(self.route4, indent=4))
        #         for y in self.route4:
        #             self.step.genInfo(y)
        #             self.m1 = re.search(r"UP", y)
        #             if self.m1 is not None:
        #                 self.step.genInfo("%s is UP. " % route1)
        #                 self.sp1flag1 = 1
        #                 break
        #
        # if self.sp1flag1 != 1:
        #     self.step.genInfo("%s route in SP1 is not UP." % route1)
        #     raise AssertionError("%s route in SP1 is not UP." % route1)
        self.verify_route_status_in_SP(0, route1, 'UP')

    def Remote_route_UP_in_SP2(self, route1):
        # time.sleep(10)
        # self.sp1flag1 = 0
        # self.route1 = self.spsessions[1].execute('internal query get - /cn/tunneld/subnet/state/all')
        # # self.step.genInfo(json.dumps(self.route1, indent=4))
        # self.route2 = self.route1.split('\n')
        # # self.step.genInfo(json.dumps(self.route2, indent=4))
        # self.route3 = []
        # for x in self.route2:
        #     a1 = x.replace('\r', '')
        #     self.route3.append(a1)
        # # self.step.genInfo(json.dumps(self.route3, indent=4))
        # for x in self.route3:
        #     self.m = re.search(r'%s' % route1, x)
        #     if self.m is not None:
        #         self.route4 = x.split('|')
        #         self.step.genInfo(" =========================================== ")
        #         # self.step.genInfo(json.dumps(self.route4, indent=4))
        #         for y in self.route4:
        #             self.step.genInfo(y)
        #             self.m1 = re.search(r"UP", y)
        #             if self.m1 is not None:
        #                 self.step.genInfo("%s is UP. " % route1)
        #                 self.sp1flag1 = 1
        #                 break
        #
        # if self.sp1flag1 != 1:
        #     self.step.genInfo("%s route in SP2 is not UP." % route1)
        #     raise AssertionError("%s route in SP2 is not UP." % route1)
        self.verify_route_status_in_SP(1, route1, 'UP')

    def Find_remote_connected_IP_SP1_subnetTable(self, route1):
        time.sleep(10)
        self.sp1flag1 = 0
        for x in range(10):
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
                    self.step.genInfo(json.dumps(self.route3, indent=4))
                    for x in self.route3:
                        self.m = re.search(r'%s' % route1, x)
                        if self.m is not None:
                            self.m1 = re.search(r'%s' % self.vra6_g5, x)
                            if self.m1 is not None:
                                self.step.genInfo("Found %s in SP1 subnet table. " % route1)
                                self.sp1flag1 = 1
                                break
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("%s route in SP1 is not found." % route1)
            raise AssertionError("%s route in SP1 is not found." % route1)

    def Find_remote_connected_IP_status_SP1(self, route1):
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
            self.m = re.search(r'%s' % route1, x)
            if self.m is not None:
                self.m1 = re.search(r'10\.21\.62\.200', x)
                if self.m1 is not None:
                    self.route4 = x.split('|')
                    self.step.genInfo(" =========================================== ")
                    # self.step.genInfo(json.dumps(self.route4, indent=4))
                    for y in self.route4:
                        self.step.genInfo(y)
                        self.m2 = re.search(r"UP", y)
                        if self.m2 is not None:
                            self.step.genInfo("%s is UP. " % route1)
                            self.sp1flag1 = 1
                            break

        if self.sp1flag1 != 1:
            self.step.genInfo("%s route in SP1 is not UP." % route1)
            raise AssertionError("%s route in SP1 is not UP." % route1)

    def Remote_route_DOWN_in_SP1(self, route1):
        time.sleep(10)
        # self.sp1flag1 = 0
        # self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
        # # self.step.genInfo(json.dumps(self.route1, indent=4))
        # self.route2 = self.route1.split('\n')
        # # self.step.genInfo(json.dumps(self.route2, indent=4))
        # self.route3 = []
        # for x in self.route2:
        #     a1 = x.replace('\r', '')
        #     self.route3.append(a1)
        # # self.step.genInfo(json.dumps(self.route3, indent=4))
        # for x in self.route3:
        #     self.m = re.search(r'%s' % route1, x)
        #     if self.m is not None:
        #         self.route4 = x.split('|')
        #         self.step.genInfo(" =========================================== ")
        #         # self.step.genInfo(json.dumps(self.route4, indent=4))
        #         for y in self.route4:
        #             self.step.genInfo(y)
        #             self.m1 = re.search(r"DOWN", y)
        #             if self.m1 is not None:
        #                 self.step.genInfo("%s is DOWN -correct . " % route1)
        #                 self.sp1flag1 = 1
        #                 break
        #
        # if self.sp1flag1 != 1:
        #     self.step.genInfo("%s route in SP1 is not down - not correct." % route1)
        #     raise AssertionError("%s route in SP1 is not down - not correct." % route1)
        self.verify_route_status_in_SP(0, route1, 'DOWN')

    def Remote_route_nextHop_status_in_SP1(self, route1, nh1):
        time.sleep(10)
        # self.sp1flag1 = 0
        # for x in range(10):
        #     if self.sp1flag1 == 0:
        #         time.sleep(10)
        #         self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
        #         # self.step.genInfo(json.dumps(self.route1, indent=4))
        #         self.route2 = self.route1.split('\n')
        #         # self.step.genInfo(json.dumps(self.route2, indent=4))
        #         self.route3 = []
        #         for x in self.route2:
        #             a1 = x.replace('\r', '')
        #             self.route3.append(a1)
        #             # self.step.genInfo(json.dumps(self.route3, indent=4))
        #             for x in self.route3:
        #                 self.m = re.search(r'%s' % route1, x)
        #                 if self.m is not None:
        #                     self.route4 = x.split('|')
        #                     self.step.genInfo(" =========================================== ")
        #                     # self.step.genInfo(json.dumps(self.route4, indent=4))
        #                     for y in self.route4:
        #                         self.step.genInfo(y)
        #                         self.m1 = re.search(r"nexthop_%s" % nh1, y)
        #                         self.m2 = re.search(r"resolved nexthop %s" % nh1, y)
        #                         if self.m1 is not None or self.m2 is not None:
        #                             self.step.genInfo("%s nexthop is resolved. " % route1)
        #                             self.sp1flag1 = 1
        #                             break
        #     else:
        #         break
        #
        # if self.sp1flag1 != 1:
        #     self.step.genInfo("%s route next hop in SP1 is not resolved." % route1)
        #     raise AssertionError("%s route next hop in SP1 is not resolved." % route1)
        self.verify_route_nexthop_resolved_in_SP(sp_idx=0, exp_route=route1, exp_nh=nh1)

    def Find_remote_connected_IP_SP1_resolved(self, route1, nh1):
        # time.sleep(10)
        # self.sp1flag1 = 0
        # for x in range(10):
        #     if self.sp1flag1 == 0:
        #         time.sleep(10)
        #         self.route1 = self.spsessions[0].execute('internal query get - /cn/tunneld/subnet/state/all')
        #         # self.step.genInfo(json.dumps(self.route1, indent=4))
        #         self.route2 = self.route1.split('\n')
        #         # self.step.genInfo(json.dumps(self.route2, indent=4))
        #         self.route3 = []
        #         for x in self.route2:
        #             a1 = x.replace('\r', '')
        #             self.route3.append(a1)
        #             # self.step.genInfo(json.dumps(self.route3, indent=4))
        #             for x in self.route3:
        #                 self.m = re.search(r'%s' % route1, x)
        #                 if self.m is not None:
        #                     self.m1 = re.search(r'%s' % self.vra6_g5, x)
        #                     if self.m1 is not None:
        #                         self.route4 = x.split('|')
        #                         self.step.genInfo(" =========================================== ")
        #                         # self.step.genInfo(json.dumps(self.route4, indent=4))
        #                         for y in self.route4:
        #                             self.step.genInfo(y)
        #                             self.m1 = re.search(r"nexthop_%s" % nh1, y)
        #                             self.m2 = re.search(r"resolved nexthop %s" % nh1, y)
        #                             if self.m2 is not None or self.m1 is not None:
        #                                 self.step.genInfo("%s nexthop is resolved. " % route1)
        #                                 self.sp1flag1 = 1
        #                                 break
        #     else:
        #         break
        #
        # if self.sp1flag1 != 1:
        #     self.step.genInfo("%s route next hop in SP1 is not resolved." % route1)
        #     raise AssertionError("%s route next hop in SP1 is not resolved." % route1)
        self.verify_route_nexthop_resolved_in_SP(sp_idx=0, exp_route=route1, exp_nh=nh1)

    def VR6_has_the_route(self, theroute):
        # self.sp1flag2 = 0
        # self.count = 0
        #
        # while self.count < 6:
        #     if self.sp1flag2 == 0:
        #         time.sleep(10)
        #         vrc4 = ['show ip bgp']
        #         for x in vrc4:
        #             self.out1 = self.vrs[0]['vr_sess'].execute(x)
        #             self.step.genInfo(self.out1)
        #             self.out2 = self.out1.split('\n')
        #             self.out3 = self.out2[<redacted-ip>]
        #             self.step.genInfo(" ===================================== ")
        #             self.step.genInfo(json.dumps(self.out3, indent=4))
        #             for x in self.out3:
        #                 self.step.genInfo(x)
        #                 self.m = re.search(r'%s' % theroute, x)
        #                 if self.m is not None:
        #                     self.sp1flag2 = 1
        #                     break
        #     else:
        #         break
        #     self.step.genInfo("self.count : %s" % self.count)
        #     self.count = self.count + 1
        #
        # if self.sp1flag2 != 1:
        #     self.step.genInfo(" VR6 not received %s." % theroute)
        #     raise AssertionError(" VR6 does not have %s  " % theroute)
        self.verify_VR_Route(exp_route=theroute, exp_cnt=1, vr_idx=0, vr_na='VR6')

    def VR2_has_the_route_sameSub(self, theroute):
        # self.sp1flag2 = 0
        # self.count = 0
        #
        # while self.count < 6:
        #     if self.sp1flag2 == 0:
        #         time.sleep(10)
        #         vrc4 = ['show ip bgp']
        #         for x in vrc4:
        #             self.out1 = self.vrs[1]['vr_sess'].execute(x)
        #             self.step.genInfo(self.out1)
        #             self.out2 = self.out1.split('\n')
        #             self.out3 = self.out2[<redacted-ip>]
        #             self.step.genInfo(" ===================================== ")
        #             self.step.genInfo(json.dumps(self.out3, indent=4))
        #             for x in self.out3:
        #                 self.step.genInfo(x)
        #                 self.m = re.search(r'%s' % theroute, x)
        #                 if self.m is not None:
        #                     self.sp1flag2 = 1
        #                     break
        #     else:
        #         break
        #     self.step.genInfo("self.count : %s" % self.count)
        #     self.count = self.count + 1
        #
        # if self.sp1flag2 != 1:
        #     self.step.genInfo(" VR2 not received %s." % theroute)
        #     raise AssertionError(" VR2 does not have %s  " % theroute)
        self.verify_VR_Route(exp_route=theroute, exp_cnt=1, vr_idx=1, vr_na='VR2')

    def VR16_has_the_route_sameSub(self, theroute):
        # self.sp1flag2 = 0
        # self.count = 0
        #
        # while self.count < 6:
        #     if self.sp1flag2 == 0:
        #         time.sleep(10)
        #         vrc4 = ['show ip bgp']
        #         for x in vrc4:
        #             self.out1 = self.vrs[5]['vr_sess'].execute(x)
        #             self.step.genInfo(self.out1)
        #             self.out2 = self.out1.split('\n')
        #             self.out3 = self.out2[<redacted-ip>]
        #             self.step.genInfo(" ===================================== ")
        #             self.step.genInfo(json.dumps(self.out3, indent=4))
        #             for x in self.out3:
        #                 self.step.genInfo(x)
        #                 self.m = re.search(r'%s' % theroute, x)
        #                 if self.m is not None:
        #                     self.sp1flag2 = 1
        #                     break
        #     else:
        #         break
        #     self.step.genInfo("self.count : %s" % self.count)
        #     self.count = self.count + 1
        #
        # if self.sp1flag2 != 1:
        #     self.step.genInfo(" VR16 not received %s." % theroute)
        #     raise AssertionError(" VR16 does not have %s  " % theroute)
        self.verify_VR_Route(exp_route=theroute, exp_cnt=1, vr_idx=5, vr_na='VR16')

    def VR15_has_the_route_sameSub(self, theroute):
        # self.sp1flag2 = 0
        # self.count = 0
        #
        # while self.count < 6:
        #     if self.sp1flag2 == 0:
        #         time.sleep(10)
        #         vrc4 = ['show ip bgp']
        #         for x in vrc4:
        #             self.out1 = self.vrs[3]['vr_sess'].execute(x)
        #             self.step.genInfo(self.out1)
        #             self.out2 = self.out1.split('\n')
        #             self.out3 = self.out2[<redacted-ip>]
        #             self.step.genInfo(" ===================================== ")
        #             self.step.genInfo(json.dumps(self.out3, indent=4))
        #             for x in self.out3:
        #                 self.step.genInfo(x)
        #                 self.m = re.search(r'%s' % theroute, x)
        #                 if self.m is not None:
        #                     self.sp1flag2 = 1
        #                     break
        #     else:
        #         break
        #     self.step.genInfo("self.count : %s" % self.count)
        #     self.count = self.count + 1
        #
        # if self.sp1flag2 != 1:
        #     self.step.genInfo(" VR15 not received %s." % theroute)
        #     raise AssertionError(" VR15 does not have %s  " % theroute)
        self.verify_VR_Route(exp_route=theroute, exp_cnt=1, vr_idx=3, vr_na='VR15')

    def verify_VR_Route(self, exp_route, exp_cnt=1, vr_idx=2, vr_na='VR5'):
        self.step.genStep('Check and verify the route %s on %s, exp_cnt: %s' % (exp_route, vr_na, exp_cnt))
        found = 0
        for num in range(1, 21):
            ret_out = self.vrs[int(vr_idx)]['vr_sess'].execute('show ip bgp | include %s' % exp_route)
            self.step.genInfo('Loop: %s, ret_out: %s' % (num, ret_out))
            found = ret_out.count(str(exp_route))
            if (found >= 1 and exp_cnt == 1) or (found == 0 and exp_cnt == 0):
                break
            else:
                time.sleep(10)
        if exp_cnt == 1:
            if found >= 1:
                self.step.genInfo(" %s received route %s." % (vr_na, exp_route))
            else:
                self.step.genInfo(" %s does not received route %s." % (vr_na, exp_route))
            assert_equal(found, 1)
        else:
            if found == 0:
                self.step.genInfo(" %s did not receive the route %s, Correct." % (vr_na, exp_route))
            else:
                self.step.genInfo(" %s still received the route %s, Not Correct." % (vr_na, exp_route))
            assert_equal(found, 0)

    def VR5_has_the_route(self, theroute):
        # self.sp1flag2 = 0
        # self.count = 0
        # while self.count < 6:
        #     if self.sp1flag2 == 0:
        #         time.sleep(10)
        #         vrc4 = ['show ip bgp | include %s' % theroute]
        #         for x in vrc4:
        #             self.out1 = self.vrs[2]['vr_sess'].execute(x)
        #             # self.step.genInfo(self.out1)
        #             self.out2 = self.out1.split('\n')
        #             self.out3 = self.out2[<redacted-ip>]
        #             self.step.genInfo(" ===================================== ")
        #             # self.step.genInfo(json.dumps(self.out3, indent=4))
        #             for x in self.out3:
        #                 self.step.genInfo(x)
        #                 self.m = re.search(r'%s' % theroute, x)
        #                 if self.m is not None:
        #                     self.sp1flag2 = 1
        #                     break
        #     else:
        #         break
        #     self.step.genInfo("self.count : %s" % self.count)
        #     self.count = self.count + 1
        # if self.sp1flag2 != 1:
        #     self.step.genInfo(" VR5 not received %s." % theroute)
        #     raise AssertionError(" VR5 does not have %s  " % theroute)
        self.verify_VR_Route(exp_route=theroute, exp_cnt=1, vr_idx=2, vr_na='VR5')

    def VR5_has_NO_the_route(self, theroute):
        # self.sp1flag2 = 0
        # self.count = 0
        #
        # while self.count < 6:
        #     time.sleep(10)
        #     vrc4 = ['show ip bgp']
        #     for x in vrc4:
        #         self.out1 = self.vrs[2]['vr_sess'].execute(x)
        #         self.step.genInfo(self.out1)
        #         self.out2 = self.out1.split('\n')
        #         self.out3 = self.out2[<redacted-ip>]
        #         self.step.genInfo(" ===================================== ")
        #         self.step.genInfo(json.dumps(self.out3, indent=4))
        #         for x in self.out3:
        #             self.step.genInfo(x)
        #             self.m = re.search(r'%s' % theroute, x)
        #             if self.m is not None:
        #                 self.sp1flag2 = 1
        #                 break
        #
        #     self.step.genInfo("self.count : %s" % self.count)
        #     if self.sp1flag2 == 1:
        #         self.count = self.count + 1
        #     else:
        #         self.count = 100
        #
        # if self.sp1flag2 != 1:
        #     self.step.genInfo(" VR5 not received %s. Correct." % theroute)
        # else:
        #     self.step.genInfo(" VR5 still received %s. Not Correct." % theroute)
        #     raise AssertionError(" VR5 still has %s  " % theroute)
        self.verify_VR_Route(exp_route=theroute, exp_cnt=0, vr_idx=2, vr_na='VR5')

    def VR2_has_NO_the_route_sameSub(self, theroute):
        # self.sp1flag2 = 0
        # self.count = 0
        #
        # while self.count < 6:
        #     time.sleep(10)
        #     vrc4 = ['show ip bgp']
        #     for x in vrc4:
        #         self.out1 = self.vrs[1]['vr_sess'].execute(x)
        #         self.step.genInfo(self.out1)
        #         self.out2 = self.out1.split('\n')
        #         self.out3 = self.out2[<redacted-ip>]
        #         self.step.genInfo(" ===================================== ")
        #         self.step.genInfo(json.dumps(self.out3, indent=4))
        #         for x in self.out3:
        #             self.step.genInfo(x)
        #             self.m = re.search(r'%s' % theroute, x)
        #             if self.m is not None:
        #                 self.sp1flag2 = 1
        #                 break
        #
        #     self.step.genInfo("self.count : %s" % self.count)
        #     if self.sp1flag2 == 1:
        #         self.count = self.count + 1
        #     else:
        #         self.count = 100
        #
        # if self.sp1flag2 != 1:
        #     self.step.genInfo(" VR2 not received %s. Correct." % theroute)
        # else:
        #     self.step.genInfo(" VR2 still received %s. Not Correct." % theroute)
        #     raise AssertionError(" VR2 still has %s  " % theroute)
        self.verify_VR_Route(exp_route=theroute, exp_cnt=0, vr_idx=1, vr_na='VR2')

    def VR15_has_NO_the_route_sameSub(self, theroute):
        # self.sp1flag2 = 0
        # self.count = 0
        #
        # while self.count < 6:
        #     time.sleep(10)
        #     vrc4 = ['show ip bgp']
        #     for x in vrc4:
        #         self.out1 = self.vrs[3]['vr_sess'].execute(x)
        #         self.step.genInfo(self.out1)
        #         self.out2 = self.out1.split('\n')
        #         self.out3 = self.out2[<redacted-ip>]
        #         self.step.genInfo(" ===================================== ")
        #         self.step.genInfo(json.dumps(self.out3, indent=4))
        #         for x in self.out3:
        #             self.step.genInfo(x)
        #             self.m = re.search(r'%s' % theroute, x)
        #             if self.m is not None:
        #                 self.sp1flag2 = 1
        #                 break
        #
        #     self.step.genInfo("self.count : %s" % self.count)
        #     if self.sp1flag2 == 1:
        #         self.count = self.count + 1
        #     else:
        #         self.count = 100
        #
        # if self.sp1flag2 != 1:
        #     self.step.genInfo(" VR15 not received %s. Correct." % theroute)
        # else:
        #     self.step.genInfo(" VR15 still received %s. Not Correct." % theroute)
        self.verify_VR_Route(exp_route=theroute, exp_cnt=0, vr_idx=3, vr_na='VR15')

    def VR16_has_NO_the_route_sameSub(self, theroute):
        # self.sp1flag2 = 0
        # self.count = 0
        #
        # while self.count < 18:
        #     time.sleep(10)
        #     vrc4 = ['show ip bgp']
        #     for x in vrc4:
        #         self.out1 = self.vrs[5]['vr_sess'].execute(x)
        #         self.step.genInfo(self.out1)
        #         self.out2 = self.out1.split('\n')
        #         # self.out3 = self.out2[<redacted-ip>]
        #         # self.step.genInfo(" ===================================== ")
        #         # self.step.genInfo(json.dumps(self.out3, indent=4))
        #         for x in self.out2:
        #             self.step.genInfo(x)
        #             self.m = re.search(r'%s' % theroute, x)
        #             if self.m is not None:
        #                 self.step.genInfo("Match %s" % self.m)
        #                 self.sp1flag2 = 1
        #                 break
        #
        #     self.step.genInfo("self.count : %s" % self.count)
        #     if self.sp1flag2 == 1:
        #         self.count = self.count + 1
        #         self.sp1flag2 = 0
        #     else:
        #         self.count = 100
        #
        # if self.sp1flag2 != 1:
        #     self.step.genInfo(" VR16 not received %s. Correct." % theroute)
        # else:
        #     self.step.genInfo(" VR16 still received %s. Not Correct." % theroute)
        #     raise AssertionError(" VR16 still has %s  " % theroute)
        self.verify_VR_Route(exp_route=theroute, exp_cnt=0, vr_idx=5, vr_na='VR16')

    def LpBack_find_route_in_SP1(self, routeOne):
        flag100 = 0
        y = 0
        while y <= 10:
            time.sleep(10)
            self.step.genInfo(" ** y = : %s" % y)
            self.route1 = self.spsessions[0].execute('show bgp route-table')
            self.step.genInfo(json.dumps(self.route1, indent=4))
            self.route2 = self.route1.split('\n')
            self.step.genInfo(json.dumps(self.route2, indent=4))
            for x in self.route2:
                self.step.genInfo(x)
                m1 = re.search(r'%s' % routeOne, x)
                if m1 is not None:
                    self.step.genInfo(" Found %s in SP1" % routeOne)
                    y = 100
                    break

        if y != 100:
            self.step.genInfo(" Not find %s in SP1" % routeOne)

    def LpBack_find_NO_route_in_SP1(self, routeOne):
        flag100 = 0
        self.count = 0
        while self.count <= 10:
            time.sleep(10)
            self.route1 = self.spsessions[0].execute('show bgp route-table')
            self.step.genInfo(json.dumps(self.route1, indent=4))
            self.route2 = self.route1.split('\n')
            self.step.genInfo(json.dumps(self.route2, indent=4))
            for x in self.route2:
                self.step.genInfo(x)
                m1 = re.search(r'%s' % routeOne, x)
                if m1 is not None:
                    self.step.genInfo(" Still found %s in SP1" % routeOne)
                    flag100 = 1
                    break

            self.step.genInfo("self.count : %s" % self.count)
            if flag100 == 1:
                self.count = self.count + 1
            else:
                self.count = 100

        if flag100 != 0:
            self.step.genInfo(" Still found %s in SP1" % routeOne)
            raise AssertionError(" Still found %s in SP1" % routeOne)
        else:
            self.step.genInfo(" Not find %s in SP1 - Correct." % routeOne)

    def Find_NO_route_showBgpRouteTable_SP1(self, routeOne):
        flag100 = 0
        self.count = 0
        while self.count <= 10:
            time.sleep(10)
            self.route1 = self.spsessions[0].execute('show bgp route-table')
            self.step.genInfo(json.dumps(self.route1, indent=4))
            self.route2 = self.route1.split('\n')
            self.step.genInfo(json.dumps(self.route2, indent=4))
            for x in self.route2:
                self.step.genInfo(x)
                m1 = re.search(r'%s' % routeOne, x)
                if m1 is not None:
                    self.step.genInfo(" Still found %s in SP1" % routeOne)
                    flag100 = 1
                    break

            self.step.genInfo("self.count : %s" % self.count)
            if flag100 == 1:
                self.count = self.count + 1
            else:
                self.count = 100

        if flag100 != 0:
            self.step.genInfo(" Still found %s in SP1" % routeOne)
            raise AssertionError(" Still found %s in SP1" % routeOne)
        else:
            self.step.genInfo(" Not find %s in SP1 - Correct." % routeOne)

    def LpBack_Find_remote_connected_IP_status_SP1(self, route1):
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
            self.m = re.search(r'%s' % route1, x)
            if self.m is not None:
                self.m1 = re.search(r'198\.6\.6\.6', x)
                if self.m1 is not None:
                    self.route4 = x.split('|')
                    self.step.genInfo(" =========================================== ")
                    # self.step.genInfo(json.dumps(self.route4, indent=4))
                    for y in self.route4:
                        self.step.genInfo(y)
                        self.m2 = re.search(r"UP", y)
                        if self.m2 is not None:
                            self.step.genInfo("%s is UP. " % route1)
                            self.sp1flag1 = 1
                            break

        if self.sp1flag1 != 1:
            self.step.genInfo("%s route in SP1 is not UP." % route1)
            raise AssertionError("%s route in SP1 is not UP." % route1)

    def LpBack_Find_remote_connected_IP_SP1_resolved(self, route1, nh1):
        time.sleep(10)
        self.sp1flag1 = 0
        for x in range(10):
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
                        self.m = re.search(r'%s' % route1, x)
                        if self.m is not None:
                            self.m1 = re.search(r'%s' % self.vr6lo0, x)
                            if self.m1 is not None:
                                self.route4 = x.split('|')
                                self.step.genInfo(" =========================================== ")
                                # self.step.genInfo(json.dumps(self.route4, indent=4))
                                for y in self.route4:
                                    self.step.genInfo(y)
                                    self.m1 = re.search(r"nexthop_%s" % nh1, y)
                                    self.m2 = re.search(r"resolved nexthop %s" % nh1, y)
                                    self.m3 = re.search(r"%s" % nh1, y)
                                    if self.m2 is not None or self.m1 is not None or self.m3 is not None:
                                        self.step.genInfo("%s nexthop is resolved. " % route1)
                                        self.sp1flag1 = 1
                                        break
            else:
                break

        if self.sp1flag1 != 1:
            self.step.genInfo("%s route next hop in SP1 is not resolved." % route1)
            raise AssertionError("%s route next hop in SP1 is not resolved." % route1)

    def ospf_SP_VR6_VR2_VR7(self):

        self.step.genInfo(" Config VR6 ospf. ")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr6ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra6g4_zero,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra6g5_zero, "exit", "exit"]
        for x in self.ospf6:
            self.out1 = self.vrs[0]['vr_sess'].execute(x)

        self.step.genInfo(" Config VR2 ospf. ")
        self.ospf2 = ["config t", "router ospf 1", "router-id %s" % self.vr2ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra2g4_zero,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra2g2_zero, "exit", "exit"]
        for x in self.ospf2:
            self.out1 = self.vrs[1]['vr_sess'].execute(x)

        self.step.genInfo(" Config VR7 ospf. ")
        self.ospf7 = ["config t", "router ospf 1", "router-id %s" % self.vr7ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra7g4_zero, "exit", "exit"]
        for x in self.ospf7:
            self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(self.out1)

        self.step.genInfo(" Config SP1 ospf. ")
        if not self.beyond_821x:
            self.ospfSP1 = [
                "bgp disable",
                "ospf disable",
                "ospf router-id %s" % self.sp1routerid,
                (("ospf interface lan0 area 0.0.0.0")),
                "ospf enable",
                "bgp enable",
                "no ospf redistribute bgp",
                "no ospf redistribute local",
                "no ospf redistribute subnet-shared"
            ]
        else:
            self.ospfSP1 = [
                "bgp disable",
                "ospf disable",
                "ospf router-id %s" % self.sp1routerid,
                (("ospf interface lan0 area 0.0.0.0")),
                "ospf enable",
                "bgp enable",
                "rtmap custom_rtmap_to_ospf 10 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 20 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 30 set setstr action:deny"
            ]
        self.sp1.config_SP_OSPF(self.ospfSP1)

        self.step.genInfo(" Check SP1 ospf establish with VR2. ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr2ospfId)
        self.step.genInfo(json.dumps(self.isup, indent=4))
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr2ospfId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr2ospfId)
            assert_equal(self.isup, 'yes')

        self.oflag = 0
        self.step.genInfo(" Check VR2 ospf establish with VR6. ")
        self.oflag = self.VR_ospf_check(1, self.vr6ospfId)
        if self.oflag == 1:
            self.step.genInfo(" VR2 and VR6 ospf is UP. ")
        else:
            self.step.genInfo(" VR2 and VR6 ospf is UP. ")
            raise AssertionError(" VR2 and VR6 ospf is UP. ")

        self.step.genInfo(" Check VR7 ospf establish with VR6. ")
        self.oflag = self.VR_ospf_check(2, self.vr6ospfId)
        if self.oflag == 1:
            self.step.genInfo(" VR7 and VR6 ospf is UP. ")
        else:
            self.step.genInfo(" VR7 and VR6 ospf is UP. ")
            raise AssertionError(" VR7 and VR6 ospf is UP. ")

    def ospf_SP_VR6_VR2_VR7_LpBack(self):
        self.step.genInfo(" Config VR7 loopback interface. ")
        self.ospfvr7 = ["config t", "interface loopback 0", (("ip address %s 255.255.255.255")) % self.vr7lo0, "exit"]
        for x in self.ospf6:
            self.out1 = self.vrs[2]['vr_sess'].execute(x)

        self.step.genInfo(" Config SP1 loopback interface. ")
        self.ospfc = [(('interface lo0 virtual loopback ipaddress %s netmask 255.255.255.255')) % self.sp1lo0]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genInfo(" Config VR6 ospf. ")
        self.ospf6 = ["config t", "router ospf 1", (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra6g4_zero,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra6g5_zero, "exit", "exit"]
        for x in self.ospf6:
            self.out1 = self.vrs[0]['vr_sess'].execute(x)

        self.ospf2 = ["config t", "router ospf 1", (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra2g4_zero,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra2g2_zero, "exit", "exit"]
        for x in self.ospf2:
            self.out1 = self.vrs[1]['vr_sess'].execute(x)

        self.ospf7 = ["config t", "rouer ospf 1", (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra7g4_zero,
                      (("network %s 0.0.0.0 area 0.0.0.0")) % self.vr7lo0, "exit", "exit"]
        for x in self.ospf7:
            self.out1 = self.vrs[2]['vr_sess'].execute(x)

        self.step.genInfo(" Config SP1 ospf. ")

    def config_VR7_SP1Lan0_ibgp_with_ospf(self):

        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra7routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan0,
                       "neigh %s soft-reconfiguration inbound" % self.sp1_lan0, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'ospf disable',
            'bgp disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vra7_g4, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vra7_g4)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra7_g4, 0)

        self.ospfc = ['ip route %s /24 %s lan0 1' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP1 Lan0, VRA7 iBGP is established ")
        for x in range(2):
            time.sleep(10)
            bgpupOSPF = self.sp1.verifyBGPPeerState(self.vra7_g4)
            if bgpupOSPF == 1:
                self.step.genInfo(' == SP1 Lan0 ibgp with VRA7 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan0 ibgp with VRA7 is NOT up. ==')
                # assert_equal(bgpup, '1')
        return bgpupOSPF

    def config_VR7_SP1Lan0_Ebgp_with_ospf(self):

        self.vr2cli = ["config t", "router bgp 2000", "bgp router-id %s" % self.vra7routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan0,
                       "neigh %s soft-reconfiguration inbound" % self.sp1_lan0, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 2000", "neighbor %s ebgp-multihop 255" % self.sp1_lan0, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'ospf disable',
            'bgp disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 2000 %s' % (self.vra7_g4, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vra7_g4)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra7_g4, 0)

        self.ospfc = ['ip route %s /24 %s lan0 1' % (self.vra7g4_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep("Verify SP1 Lan0, VRA7 eBGP is established ")
        for x in range(5):
            time.sleep(10)
            bgpupOSPF = self.sp1.verifyBGPPeerState(self.vra7_g4)
            if bgpupOSPF == 1:
                self.step.genInfo(' == SP1 Lan0 ebgp with VRA7 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan0 ebgp with VRA7 is NOT up. ==')
                # assert_equal(bgpup, '1')
        return bgpupOSPF

    def VR7_redis_Connect_Static_to_SP1(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0032') + "/32 in VR7."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr7static2, self.vra6_g4), "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)
        self.step.genInfo((" Config " + lab_credentials.get('ip_0019') + "/32"))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr7static, self.tga4_eth1),
                       ("ip prefix-list 1117 permit " + lab_credentials.get('ip_0019') + "/32"), "route-map 1117", "match ip address prefix-list 1117",
                       "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)
        self.step.genInfo(" Config access-list ")
        self.vr2cli = ["config t", ("access-list 20 deny host " + lab_credentials.get('ip_0516')), ("access-list 20 deny " + lab_credentials.get('ip_0449') + (" 0.0.255.255")),
                       ("access-list 20 deny " + lab_credentials.get('ip_2882') + (" 0.255.255.255")), "access-list 20 permit any", "exit"]
        for x in self.vr2cli:
            self.a1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.a1)
        self.step.genInfo(" Config access-list-1")
        self.vr2cli = ["config t", "route-map nomgmt permit 10", "match ip address 20", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)
        self.step.genInfo(" Config access-list-3 ")
        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map nomgmt out" % self.sp1_lan0,
                       "neighbor %s distribute-list 20 out" % self.sp1_lan0, "redistribute connect",
                       "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

    def deleteConfig_reconfig_Loopback_EBGP(self):
        self.step.genInfo(" Delete VR7 bgp config. ")
        out1 = self.vrs[2]['vr_sess'].execute("show run", timeout=180)
        self.vrs[2]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 is not None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[2]['vr_sess'].execute(v1, timeout=180)
        self.vrs[2]['vr_sess'].execute("exit", timeout=180)

        self.step.genInfo(" Delete SP1 bgp config. ")
        self.ospfc = ['no bgp neighbor %s ' % self.vr7lo0, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config ibgp between SP1 loopback and VR7 loopback again. ")
        self.isok = self.config_VR7_SP1Lan0_EBGP_with_ospf_Loopback()
        return self.isok

    def config_loopback_VR7_SP1(self):
        self.step.genInfo(" Config VR7 loopback interface. ")
        self.ospfvr7 = ["config t", "interface loopback 0", (("ip address %s 255.255.255.255")) % self.vr7lo0, "exit"]
        for x in self.ospfvr7:
            self.out1 = self.vrs[2]['vr_sess'].execute(x)

        self.step.genInfo(" Config SP1 loopback interface. ")
        self.ospfc = [(('interface lo0 virtual loopback ipaddress %s netmask 255.255.255.255')) % self.sp1lo0]
        self.sp1.config_SP_OSPF(self.ospfc)

    def config_VR7_SP1Lan0_ibgp_with_ospf_Loopback(self):

        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra7routerid,
                       "neighbor %s remote-as 120" % self.sp1lo0, "neigh %s soft-reconfiguration inbound" % self.sp1lo0,
                       "neigh %s update-source loopback 0" % self.sp1lo0, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'ospf disable',
            'bgp disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vr7lo0, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vr7lo0)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr7lo0, 0)

        self.step.genStep("Verify SP1 Lan0, VRA7 iBGP is established ")
        for x in range(1):
            time.sleep(5)
            bgpupOSPFLpbk = self.sp1.verifyBGPPeerState(self.vr7lo0)
            if bgpupOSPFLpbk == 1:
                self.step.genInfo(' == SP1 Lan0 ibgp with VRA7 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan0 ibgp with VRA7 is NOT up. ==')
                # assert_equal(bgpup, '1')
        return bgpupOSPFLpbk

    def deleteConfig_reconfig_Loopback(self):
        self.step.genInfo(" Delete VR7 bgp config. ")
        out1 = self.vrs[2]['vr_sess'].execute("show run", timeout=180)
        self.vrs[2]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 is not None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[2]['vr_sess'].execute(v1, timeout=180)
        self.vrs[2]['vr_sess'].execute("exit", timeout=180)

        self.step.genInfo(" Delete SP1 bgp config. ")
        self.ospfc = ['no bgp neighbor %s ' % self.vr7lo0, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config ibgp between SP1 loopback and VR7 loopback again. ")
        self.isok = self.config_VR7_SP1Lan0_ibgp_with_ospf_Loopback()
        return self.isok

    def No_Shut_VR6g2(self):
        self.ospf7 = ["config t", "interface GigabitEthernet2", "no shut", "exit"]
        for x in self.ospf7:
            self.out1 = self.vrs[0]['vr_sess'].execute(x)

    def Shut_VR6g2(self):
        self.ospf7 = ["config t", "interface gig 2", "shut", "exit"]
        for x in self.ospf7:
            self.out1 = self.vrs[0]['vr_sess'].execute(x)

    def deleteConfig_reconfig(self):
        self.step.genInfo(" Delete VR7 bgp config. ")
        out1 = self.vrs[2]['vr_sess'].execute("show run", timeout=180)
        self.vrs[2]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 is not None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[2]['vr_sess'].execute(v1, timeout=180)

        self.vrs[2]['vr_sess'].execute("exit", timeout=180)

        self.step.genInfo(" Delete SP1 bgp config. ")
        self.ospfc = ['no bgp neighbor %s ' % self.vra7_g4, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config ibgp between SP1 Lan0 and VR7 G4 again. ")
        self.isok = self.config_VR7_SP1Lan0_ibgp_with_ospf()
        return self.isok

    def deleteConfig_reconfig_EBGP(self):
        self.step.genInfo(" Delete VR7 bgp config. ")
        out1 = self.vrs[2]['vr_sess'].execute("show run", timeout=180)
        self.vrs[2]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 is not None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[2]['vr_sess'].execute(v1, timeout=180)

        self.vrs[2]['vr_sess'].execute("exit", timeout=180)

        self.step.genInfo(" Delete SP1 bgp config. ")
        self.ospfc = ['no bgp neighbor %s ' % self.vra7_g4, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config ebgp between SP1 Lan0 and VR7 G4 again. ")
        self.isok = self.config_VR7_SP1Lan0_Ebgp_with_ospf()
        return self.isok

    def config_VR7_SP1Lan0_EBGP_with_ospf_Loopback(self):

        self.vr2cli = ["config t", "router bgp 2000", "bgp router-id %s" % self.vra7routerid,
                       "neighbor %s remote-as 120" % self.sp1lo0, "neighbor %s ebgp-multihop 10" % self.sp1lo0,
                       "neigh %s soft-reconfiguration inbound" % self.sp1lo0,
                       "neigh %s update-source loopback 0" % self.sp1lo0, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'ospf disable',
            'bgp disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 2000 %s' % (self.vr7lo0, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vr7lo0)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr7lo0, 0)

        self.step.genStep("Verify SP1 Lan0, VRA7 EBGP is established ")
        for x in range(1):
            time.sleep(1)
            bgpupOSPFLpbk = self.sp1.verifyBGPPeerState(self.vr7lo0)
            if bgpupOSPFLpbk == 1:
                self.step.genInfo(' == SP1 Lan0 Ebgp with VRA7 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan0 ebgp with VRA7 is NOT up. ==')
                # assert_equal(bgpup, '1')
        return bgpupOSPFLpbk

    def config_VR7_redis_connect_static(self):

        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr7static, self.tga4_eth1),
                       (("ip route %s 255.255.255.255 %s")) % (self.vr7static2, self.vra6_g4), "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospf7 = ["config t", "router bgp 2000", "redistribute connected", "redistribute static", "exit"]
        for x in self.ospf7:
            self.out1 = self.vrs[2]['vr_sess'].execute(x)

    def config_VR7_redis_static(self):

        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr7static, self.tga4_eth1),
                       (("ip route %s 255.255.255.255 %s")) % (self.vr7static2, self.vra6_g4), "exit"]
        for x in self.vr2cli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospf7 = ["config t", "router bgp 2000", "neighbor %s route-map nomgmt out" % self.sp1lo0,
                      "neighbor %s distribute-list 20 out" % self.sp1lo0, "redistribute static", "exit"]
        for x in self.ospf7:
            self.out1 = self.vrs[2]['vr_sess'].execute(x)

    def ospf_SP_VR6_VR2(self):

        self.ospf6 = ["config t", "interface gig 2", "no shut", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genInfo(" Config VR6 ospf. ")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr6ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra6g2_zero,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra6g5_zero, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genInfo(" Config VR2 ospf. ")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr2ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra2g4_zero, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genInfo(" Config SP1 ospf. ")
        if not self.beyond_821x:
            self.ospfSP1 = [
                "bgp disable",
                "ospf disable",
                "ospf router-id %s" % self.sp1routerid,
                (("ospf interface lan2 area 0.0.0.0")),
                "ospf enable",
                "bgp enable",
                "no ospf redistribute bgp",
                "no ospf redistribute local",
                "no ospf redistribute subnet-shared"
            ]
        else:
            self.ospfSP1 = [
                "bgp disable",
                "ospf disable",
                "ospf router-id %s" % self.sp1routerid,
                (("ospf interface lan2 area 0.0.0.0")),
                "ospf enable",
                "bgp enable",
                "rtmap custom_rtmap_to_ospf 10 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 20 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 30 set setstr action:deny"
            ]
        self.sp1.config_SP_OSPF(self.ospfSP1)

        self.step.genInfo(" Check VR2 ospf establish with VR6. ")
        self.out1 = self.vrs[1]['vr_sess'].execute("sh ip ospf neighbor")
        self.z = 0
        while self.z <= 10:
            time.sleep(5)
            self.vr2ospf = self.vr2.ShowIpOspfNeighbor(self.out1, self.vr6ospfId)
            self.step.genInfo(json.dumps(self.vr2ospf, indent=4))

            if self.vr2ospf['IP'] == self.vr6ospfId:
                if self.vr2ospf['Ospf_role'] == "DROTHER":
                    if self.vr2ospf['State'] == 'FULL' or self.vr2ospf['State'] == '2WAY':
                        self.step.genInfo(" == ospf neighbor is formed. == ")
                        self.z = 100
                if self.vr2ospf['State'] == 'FULL':
                    self.step.genInfo(" == ospf neighbor is formed. == ")
                    self.z = 100
            self.z = self.z + 1
        if self.z != 101:
            raise AssertionError(" ospf neighbor is not formed. ")

        self.step.genInfo(" Check VR6 ospf establish with VR2. ")
        self.out1 = self.vrs[0]['vr_sess'].execute("sh ip ospf neighbor")
        self.vr2ospf = self.vr6.ShowIpOspfNeighbor(self.out1, self.vr2ospfId)
        self.step.genInfo(json.dumps(self.vr2ospf, indent=4))

        self.step.genInfo(" Check SP1 ospf establish with VR6. ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr6ospfId)
        self.step.genInfo(json.dumps(self.isup, indent=4))
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr2ospfId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr2ospfId)
            assert_equal(self.isup, 'yes')

    def config_VR2_SP1Lan2_ibgp_with_ospf(self):
        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vra2routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_lan2, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'ospf disable',
            'bgp disable',
            'bgp asn 120',
            "bgp router-id %s" % self.sp1routerid,
            'bgp neighbor %s remote-as 120 %s' % (self.vra2_g4, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vra2_g4)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra2_g4, 0)

        self.step.genStep("Verify SP1 Lan2, VRA2 iBGP is established ")
        bgpupOK = self.sp1.verifyBGPPeerState(self.vra2_g4)
        if bgpupOK == 1:
            self.step.genInfo(' == SP1 Lan2 ibgp with VRA2 is UP.')
        else:
            self.step.genInfo('== SP1 Lan2 ibgp with VRA2 is NOT up. ==')
            # assert_equal(bgpupOK, '1')
        return bgpupOK

    def deleteConfig_reconfig_VR2(self):
        self.step.genInfo(" Delete VR2 bgp config. ")
        out1 = self.vrs[1]['vr_sess'].execute("show run", timeout=180)
        self.vrs[1]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 is not None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[1]['vr_sess'].execute(v1, timeout=180)

        self.vrs[1]['vr_sess'].execute("exit", timeout=180)

        self.step.genInfo(" Delete SP1 bgp config. ")
        self.ospfc = ['no bgp neighbor %s ' % self.vra2_g4, 'no bgp as-path-advertise enable',
                      'no bgp graceful-restart enable', 'no bgp asn 120', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Config ibgp between SP1 Lan0 and VR2 G4 again. ")
        self.isok = self.config_VR2_SP1Lan2_ibgp_with_ospf()
        return self.isok

    def VR2_redis_Connect_Static(self):
        self.step.genStep((" VR2 config " + lab_credentials.get('ip_0014') + "/32, nexthop tga1."))
        self.vr2cli = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr2static, self.tga1_eth1),
                       (("ip route %s 255.255.255.255 %s")) % (self.vr2static2, self.vra6_g5), "exit"]
        for x in self.vr2cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 120", "redistribute connect", "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

    def BGPMultiHop_VR6_VR2_VR8_VR15_VR7_VR16(self):
        self.step.genStep(" Login VR6, VR2, VR8, VR15, VR7, VR16")
        self.vr_names = ["VR6", "VR2", "VR8", "VR15", "VR7", "VR16"]
        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)
        self.vr6 = OSPF_VR_lib()
        self.vr2 = OSPF_VR_lib()
        self.vr8 = OSPF_VR_lib()
        self.vr15 = OSPF_VR_lib()
        self.vr7 = OSPF_VR_lib()
        self.vr16 = OSPF_VR_lib()
        self.__CleanupVRs(self.vr_names)

    def ospf_SP_VR8_VR15(self):
        self.step.genInfo(" Config VR8 ospf. ")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr8ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra8g2_zero,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra8g5_zero, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genInfo(" Config VR15 ospf. ")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr15ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vrb15g4_zero,
                      (("network %s 255.255.255.255 area 0.0.0.0")) % self.vr15lo0, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genInfo(" Check VR8 ospf establish with SP1. ")
        self.out1 = self.vrs[2]['vr_sess'].execute("sh ip ospf neighbor")
        self.vr2ospf = self.vr8.ShowIpOspfNeighbor(self.out1, self.sp1routerid)
        self.step.genInfo(json.dumps(self.vr2ospf, indent=4))

        self.step.genInfo(" Check VR15 ospf establish with VR8. ")
        self.z = 0
        while self.z <= 10:
            time.sleep(5)
            self.out1 = self.vrs[3]['vr_sess'].execute("sh ip ospf neighbor")
            self.vr2ospf = self.vr15.ShowIpOspfNeighbor(self.out1, self.vr8ospfId)
            self.step.genInfo(json.dumps(self.vr2ospf, indent=4))

            if self.vr2ospf['IP'] == self.vr8ospfId:
                if self.vr2ospf['State'] == 'FULL':
                    self.step.genInfo(" == ospf neighbor is formed. == ")
                    self.z = 100
            self.z = self.z + 1
        if self.z != 100:
            raise AssertionError(" ospf neighbor is not formed. ")

        self.step.genInfo(" Check VR8 ospf establish with VR15. ")
        self.out1 = self.vrs[2]['vr_sess'].execute("sh ip ospf neighbor")
        self.vr2ospf = self.vr6.ShowIpOspfNeighbor(self.out1, self.vr15ospfId)
        self.step.genInfo(json.dumps(self.vr2ospf, indent=4))
        '''
        if self.vr2ospf['IP'] == self.vr15ospfId:
            if self.vr2ospf['State'] == 'FULL':
                self.step.genInfo(" == ospf neighbor is formed. == ")
            else:
                raise AssertionError(" ospf neighbor is not formed. ")
        '''

    def config_VR15_SP1Lan2_ebgp_with_ospf(self):
        self.vr2cli = ["config t", "router bgp 3000", "bgp router-id %s" % self.vrb15routerid,
                       "neighbor %s remote-as 120" % self.sp1lo0,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1lo0, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[3]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'bgp disable',
            'ospf disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 3000 %s' % (self.vr15lo0, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vr15lo0)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr15lo0, 0)

        self.step.genStep("Verify SP1 Lan2, VR15 EBGP is established ")
        bgpupOK = self.sp1.verifyBGPPeerState(self.vrb15routerid)
        if bgpupOK == 1:
            self.step.genInfo(' == SP1 Lan2 Ebgp with VR15 is UP.')
        else:
            self.step.genInfo('== SP1 Lan2 Ebgp with VR15 is NOT up. ==')
            # assert_equal(bgpup, '1')

        return bgpupOK

    def delete_VR15_SP1Lan2_reconfig_ebgp(self):
        self.ok1 = 0
        self.vr2cli = ["config t", "router bgp 3000", "exit"]
        for x in self.vr2cli:
            self.vrs[3]['vr_sess'].execute(x, timeout=180)

        self.ospfc = ['no bgp neighbor %s remote-as 3000 %s' % (self.vr15lo0, self.peer_type_keyword), 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ok1 = self.config_VR15_SP1Lan2_ebgp_with_ospf()
        return self.ok1

    def VR2_redis_Connect_Static_to_SP1(self):
        self.step.genInfo((" Config " + lab_credentials.get('ip_0014') + "/32 in VR2. Route-map redistribute to SP1."))
        self.vr2cli = ["config t", "ip prefix-list 1112 permit %s" % self.vr2static2_32,
                       "ip prefix-list 1112 permit %s" % self.vr2static_32, "route-map 1112",
                       "match ip address prefix-list 1112", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 120", "neighbor %s route-map 1112 out" % self.vr2lo0,
                       "redistribute static", "redistribute connected", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

    def config_VR16_SP1Lan2_ibgp_with_ospf(self):
        self.vr2cli = ["config t", "router bgp 120", "bgp router-id %s" % self.vrc16routerid,
                       "neighbor %s remote-as 120" % self.sp1_lan2,
                       "neighbor %s soft-reconfiguration inbound" % self.sp1_lan2, "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[5]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'bgp disable',
            'ospf disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vrc16_g4, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vrc16_g4)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vrc16_g4, 0)
        time.sleep(10)

        self.step.genStep("Verify SP1 Lan2, VR16 EBGP is established ")
        bgpupOK = self.sp1.verifyBGPPeerState(self.vrc16routerid)
        if bgpupOK == 1:
            self.step.genInfo(' == SP1 Lan2 Ebgp with VR16 is UP.')
        else:
            self.step.genInfo('== SP1 Lan2 Ebgp with VR16 is NOT up. ==')
            assert_equal(bgpupOK, '1')

    def VR16_redis_Static_to_SP1(self):
        self.step.genInfo(" Config %s, %s in VR15. Route-map redistribute to SP1." % self.vr16static, self.vr16static2)
        # self.vr2cli = ["config t", "ip prefix-list 1112 permit %s" % self.vr2static2_32, "ip prefix-list 1112 permit %s" % self.vr2static_32, "route-map 1112", "match ip address prefix-list 1112", "exit", "exit"]
        # for x in self.vr2cli:
        #    self.vrs[1]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = ["config t", "router bgp 120", "redistribute static", "exit", "exit"]
        for x in self.vr2cli:
            self.vrs[5]['vr_sess'].execute(x, timeout=180)

    def VR7_VR16_ospf_sameSub(self):

        self.step.genStep(" VR7 config ospf.")
        self.ospf6 = ["config t", "router ospf 1",
                      "router-id %s" % self.vr7ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra7g7_zero,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra7g2_zero,
                      "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[4]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" VR16 config ospf.")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr16ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vrc16g4_zero, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" SP1 config ospf. ")
        self.ospfc = [
            "bgp disable",
            "ospf disable",
            "bgp router-id %s" % self.sp1routerid,
            "ospf enable",
            "ospf interface lan2",
            "no ospf redistribute local",
            "bgp enable"
        ]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Check ospf between SP1 and VR7, VR7 and VR16")
        self.step.genInfo(" Check SP1 ospf establish with VR7. ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr7ospfId)
        self.step.genInfo(json.dumps(self.isup, indent=4))
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr7ospfId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr7ospfId)
            assert_equal(self.isup, 'yes')

        self.step.genInfo(" Check VR7 ospf establish with VR16. ")
        self.oflag = 0
        self.oflag = self.VR_ospf_check(5, self.vr7ospfId)
        if self.oflag == 1:
            self.step.genInfo(" VR7 and VR16 ospf is UP. ")
        else:
            self.step.genInfo(" VR7 and VR16 ospf is UP. ")
            raise AssertionError(" VR7 and VR16 ospf is UP. ")

    def VR7_VR16_ospf_defaultRoute(self):

        self.step.genStep(" VR7 config ospf.")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr7ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra7g7_zero,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra7g2_zero, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" VR16 config ospf.")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr16ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vrc16g4_zero, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" SP1 config ospf. ")
        self.ospfc = [
            "bgp disable",
            "ospf disable",
            "ospf router-id %s" % self.sp1routerid,
            "ospf interface lan2",
            "no ospf redistribute local",
            "ospf enable",
            "bgp enable"
        ]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" Check ospf between SP1 and VR7, VR7 and VR16")
        self.step.genInfo(" Check SP1 ospf establish with VR7. ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr7ospfId)
        self.step.genInfo(json.dumps(self.isup, indent=4))
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr7ospfId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr7ospfId)
            assert_equal(self.isup, 'yes')

        self.step.genInfo(" Check VR7 ospf establish with VR16. ")
        self.oflag = 0
        self.oflag = self.VR_ospf_check(3, self.vr7ospfId)
        if self.oflag == 1:
            self.step.genInfo(" VR7 and VR16 ospf is UP. ")
        else:
            self.step.genInfo(" VR7 and VR16 ospf is UP. ")
            raise AssertionError(" VR7 and VR16 ospf is UP. ")

    def VR7_VR16_ebgp_sameSub(self):
        self.step.genInfo(" SP1 config ebgp between SP1 and VR16")
        self.ospf6 = ["config t", "router bgp 3000", "bgp router-id %s" % self.vr16ospfId,
                      "neighbor %s remote-as 120" % self.sp1_lan2, "neighbor %s ebgp-multihop 3" % self.sp1_lan2,
                      "exit", "exit"]
        self.step.genInfo("debug1 {}".format(self.ospf6))
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" SP1 config ebgp with VR16. ")
        self.ospfc = [
            "bgp disable",
            "ospf disable",
            "bgp asn 120",
            "bgp router-id %s" % self.sp1routerid,
            "bgp neighbor %s remote-as 3000 %s" % (self.vrc16_g4, self.peer_type_keyword),
            "bgp enable",
            "ospf enable"
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vrc16_g4)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vrc16_g4, 0)

        self.step.genStep(" Check SP1 ebgp VR16 is up.")
        for x in range(10):
            time.sleep(5)
            bgpup1 = self.sp1.verifyBGPPeerState(self.vrc16_g4)
            if bgpup1 == 1:
                self.step.genInfo(' == SP1 Lan2 Ebgp with VR16 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan2 ebgp with VR16 is NOT up. ==')
                assert_equal(bgpup1, '1')

        # return bgpup1

    def VR7_VR16_ebgp_sameSub_1(self):
        self.step.genInfo(" SP1 config ebgp between SP1 and VR16")
        self.ospf6 = ["config t", "router bgp 3000", "router-id %s" % self.vr16ospfId,
                      "neighbor %s remote-as 120" % self.sp1_lan2, "neighbor %s ebgp-multihop 10" % self.sp1_lan2,
                      "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" SP1 config ebgp with VR16. ")
        self.ospfc = [
            "bgp disable",
            "ospf disable",
            "bgp router-id %s" % self.sp1routerid,
            "bgp neighbor %s remote-as 3000 %s" % (self.vrc16_g4, self.peer_type_keyword),
            "bgp enable",
            "ospf enable"
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vrc16_g4)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vrc16_g4, 0)

        self.step.genStep(" Check SP1 ebgp VR16 is up.")
        for x in range(10):
            time.sleep(5)
            bgpup1 = self.sp1.verifyBGPPeerState(self.vrc16_g4)
            if bgpup1 == 1:
                self.step.genInfo(' == SP1 Lan2 Ebgp with VR16 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan2 ebgp with VR16 is NOT up. ==')
                # assert_equal(bgpup, '1')

        return bgpup1

    def chk_VR16_SPLan2_ebgp_samSub(self):
        self.step.genStep(" Check SP1 ebgp VR16 is up.")
        for x in range(10):
            time.sleep(5)
            bgpup1 = self.sp1.verifyBGPPeerState(self.vrc16_g4)
            if bgpup1 == 1:
                self.step.genInfo(' == SP1 Lan2 Ebgp with VR16 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan2 ebgp with VR16 is NOT up. ==')
                # assert_equal(bgpup, '1')

        return bgpup1

    def VR7_VR16_ebgp_defaultRoute(self):
        self.step.genInfo(" SP1 config ebgp between SP1 and VR16")
        self.ospf6 = ["config t", "router bgp 3000", "router-id %s" % self.vr16ospfId,
                      "neighbor %s remote-as 120" % self.sp1_lan2, "neighbor %s ebgp-multihop 10" % self.sp1_lan2,
                      "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" SP1 config ebgp with VR16. ")
        self.ospfc = [
            "bgp disable",
            "ospf disable",
            "bgp router-id %s" % self.sp1routerid,
            "bgp neighbor %s remote-as 3000 %s" % (self.vrc16_g4, self.peer_type_keyword),
            "bgp enable",
            "ospf enable"
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vrc16_g4)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vrc16_g4, 0)

        self.step.genStep(" Check SP1 ebgp VR16 is up.")
        for x in range(10):
            time.sleep(5)
            bgpup1 = self.sp1.verifyBGPPeerState(self.vrc16_g4)
            if bgpup1 == 1:
                self.step.genInfo(' == SP1 Lan2 Ebgp with VR16 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan2 ebgp with VR16 is NOT up. ==')
                assert_equal(bgpup1, '1')

    def VR2_config_lo0_sameSub(self):
        self.step.genStep(" VR2 config loopback interface.")
        self.ospf6 = ["config t", "inter loopback 0", (("ip address %s 255.255.255.255")) % self.vr2lo0, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def VR6_VR2_ospf_sameSub(self):
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr2ospfId, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr6ospfId, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" SP1 config loopback interface and participate ospf.")
        self.ospfc1 = ['interface lo0 ip address %s' % self.sp1lo0]
        self.sp1.config_SP_OSPF(self.ospfc1)

        self.step.genStep(" SP1 config loopback to be in ospf.")
        self.ospfc1 = ['no ospf redistribute local']
        self.sp1.config_SP_OSPF(self.ospfc1)

        self.step.genStep(" SP1 config loopback 0 in ospf, VR2 config loopback 0 in ospf. ")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr2ospfId,
                      (("network %s 0.0.0.0 area 0.0.0.0")) % self.vr2lo0,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra2g4_zero, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" VR6 config ospf. ")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr6ospfId,
                      (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra6g2_zero, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf61 = ["config t", "router ospf 1", (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra6g5_zero, "exit",
                       "exit"]
        for x in self.ospf61:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" Check ospf between SP1 and VR2, VR2 and VR6")
        self.step.genInfo(" Check SP1 ospf establish with VR6. ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr6ospfId)
        self.step.genInfo(json.dumps(self.isup, indent=4))
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr6ospfId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr6ospfId)
            assert_equal(self.isup, 'yes')

        self.oflag = 0
        self.step.genInfo(" Check VR2 ospf establish with VR6. ")
        self.oflag = self.VR_ospf_check(0, self.vr2ospfId)
        if self.oflag == 1:
            self.step.genInfo(" VR6 and VR2 ospf is UP. ")
        else:
            self.step.genInfo(" VR6 and VR2 ospf is UP. ")
            raise AssertionError(" VR6 and VR2 ospf is UP. ")

    def VR6_VR2_ibgp_sameSub(self):
        self.step.genInfo(" SP1 config ibgp between SP1 and VR2")
        self.ospf6 = ["config t", "router bgp 120", "router-id %s" % self.vr2ospfId, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", "router bgp 120", "neighbor %s remote-as 120" % self.sp1lo0, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", "router bgp 120", "neigh %s update-source loopback 0" % self.sp1lo0,
                      "neigh %s soft-reconfiguration inbound" % self.sp1lo0, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospfc = [
            "bgp neighbor %s remote-as 120 %s" % (self.vr2lo0, self.peer_type_keyword),
            "bgp enable"
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vr2lo0)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr2lo0, 0)

        self.step.genStep(" Check SP1 ibgp VR2 is up.")
        for x in range(10):
            time.sleep(5)
            bgpup1 = self.sp1.verifyBGPPeerState(self.vr2lo0)
            self.step.genInfo("The value: %s" % bgpup1)
            if bgpup1 == 1:
                self.step.genInfo(' == SP1 Lan2 Ibgp with VR2 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan2 Ibgp with VR2 is NOT up. ==')
                # assert_equal(bgpup, '1')

        return bgpup1

    def reconfig_VR6_VR2_ibgp_sameSub(self):
        self.ospf6 = ["config t", "no router bgp 120", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospfc = ["bgp enable", "no bgp neighbor %s " % self.vr2lo0]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.isok1 = self.VR6_VR2_ibgp_sameSub()
        return self.isok1

    def VR15_config_lo0_sameSub(self):
        self.step.genStep(" VR15 config loopback interface.")
        self.ospf6 = ["config t", "inter loopback 0", (("ip address %s 255.255.255.255")) % self.vr15lo0, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def VR8_VR15_ospf_sameSub(self):

        self.step.genStep(" VR8 config ospf . ")

        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr8ospfId, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", "router ospf 1", (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra8g2_zero, "exit",
                      "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", "router ospf 1", (("network %s 0.0.0.0 area 0.0.0.0")) % self.vr15lo0, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genStep(" VR15 config ospf.")
        self.ospf6 = ["config t", "router ospf 1", "router-id %s" % self.vr15ospfId, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", "router ospf 1", (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra8g5_zero, "exit",
                      "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", "router ospf 1", (("network %s 0.0.0.0 area 0.0.0.0")) % self.vr15lo0, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", "router ospf 1", (("network %s 0.0.0.255 area 0.0.0.0")) % self.vrb15g4_zero, "exit",
                      "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.step.genInfo(" Check SP1 ospf establish with VR8. ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vr8ospfId)
        self.step.genInfo(json.dumps(self.isup, indent=4))
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vr8ospfId)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vr8ospfId)
            assert_equal(self.isup, 'yes')

        self.step.genInfo(" Check VR8 ospf establish with VR15. ")
        self.oflag = self.VR_ospf_check(2, self.vr15ospfId)
        if self.oflag == 1:
            self.step.genInfo(" VR8 and VR15 ospf is UP. ")
        else:
            self.step.genInfo(" VR8 and VR15 ospf is UP. ")
            raise AssertionError(" VR8 and VR15 ospf is UP. ")

    def VR_ospf_check(self, vrnum, ipa):
        self.oflag10 = 0
        for x in range(12):
            time.sleep(5)
            self.out1 = self.vrs[vrnum]['vr_sess'].execute("sh ip ospf neighbor")
            self.vr8ospf = self.vr2.ShowIpOspfNeighbor(self.out1, ipa)
            if len(self.vr8ospf) != 0:
                self.step.genInfo(json.dumps(self.vr8ospf, indent=4))
                if self.vr8ospf['IP'] == ipa:
                    if self.vr8ospf['Ospf_role'] == 'DROTHER':
                        if self.vr8ospf["State"] == 'FULL' or self.vr8ospf["State"] == '2WAY':
                            self.step.genInfo(" VRs ospf neighbor is up. ")
                            self.oflag10 = 1
                    else:
                        if self.vr8ospf["State"] == 'FULL':
                            self.step.genInfo(" VRs ospf neighbor is up. ")
                            self.oflag10 = 1
        return self.oflag10

    def VR8_VR15_ibgp_sameSub(self):
        self.step.genStep(" SP1 config ibgp VR15. ")
        self.step.genStep(" VR15 config ibgp . ")
        self.ospf6 = ["config t", "router bgp 120", "neighbor %s remote-as 120" % self.sp1lo0,
                      "neighbor %s update-source loopback 0" % self.sp1lo0, "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospfc = ["bgp neighbor %s remote-as 120 %s" % (self.vr15lo0, self.peer_type_keyword), "bgp enable"]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vr15lo0)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr15lo0, 0)

        self.step.genStep(" Check SP1 ibgp VR15 is up.")
        for x in range(2):
            time.sleep(5)
            bgpup1 = self.sp1.verifyBGPPeerState(self.vr15lo0)
            self.step.genInfo("The value: %s" % bgpup1)
            if bgpup1 == 1:
                self.step.genInfo(' == SP1 Lan2 Ibgp with VR15 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan2 Ibgp with VR15 is NOT up. ==')
                # assert_equal(bgpup1, '1')
        return bgpup1

    def reconfig_VR8_VR15_ibgp_sameSub(self):
        self.ospf6 = ["config t", "no router bgp 120", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospfc = ["bgp enable", "no bgp neighbor %s " % self.vr15lo0]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.isok1 = self.VR8_VR15_ibgp_sameSub()
        return self.isok1

    def VR15_config_static_sameSub(self):
        self.step.genStep(" VR15 config static route and redistribute.")
        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr15static, self.tgb3_eth1), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr15static2, self.vra8_g5), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def VR15_redis_static_sameSub(self):
        self.ospf6 = ["config t", "router bgp 120", "redistribute static", "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def VR15_redis_static_connect_sameSub(self):
        self.ospf6 = ["config t", "router bgp 120", "redistribute static", "redistribute connect", "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def build_just_tunnel(self):
        self.step.genStep(" Building tunnel between SP1 and SP2.")
        tunnelCliCommand(self.spsessions[0], 'test1', self.sp1_wan0, self.sp2_wan0)
        tunnelCliCommand(self.spsessions[1], 'test2', self.sp2_wan0, self.sp1_wan0)
        flag = self.sp1.LoopChkTunnelOper('test1')
        if flag == "Up":
            self.step.genInfo("Tunnel from SP1 to SP2 is UP.")
        else:
            self.step.genInfo("Tunnel from SP1 to SP2 is DOWN.")
            assert_equal(flag, 'Up')
        flag = self.sp2.LoopChkTunnelOper('test2')
        if flag == "Up":
            self.step.genInfo("Tunnel from SP2 to SP1 is UP.")
        else:
            self.step.genInfo("Tunnel from SP2 to SP1 is DOWN.")
            assert_equal(flag, 'Up')

    def Config_VR2_static_sameSub(self):
        self.step.genInfo(" VR2 config static and redistribute. ")
        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr2static, self.tga1_eth1), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)
        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr2static2, self.vra6_g5), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def VR2_redis_static_sameSub(self):
        self.ospf6 = ["config t", "router bgp 120", "redistribute static", "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def Config_VR16_static_sameSub(self):
        self.step.genInfo(" VR16 config static and redistribute. ")
        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.vr16static, self.wanem3_eth3), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def VR16_redis_static_sameSub(self):
        self.ospf6 = ["config t", "router bgp 3000", "redistribute static", "exit", "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def Config_SP1_lo0(self):
        self.step.genStep(" SP1 config loopback interface and participate ospf.")
        self.ospfc1 = [(('interface lo0 virtual loopback ipaddress %s netmask 255.255.255.255')) % self.sp1lo0]
        self.sp1.config_SP_OSPF(self.ospfc1)

        self.ospfc1 = ['ospf redistribute local']
        self.sp1.config_SP_OSPF(self.ospfc1)

    def Delete_SP1_lo0(self):
        self.ospfc1 = ['no interface lo0 virtual loopback']
        self.sp1.config_SP_OSPF(self.ospfc1)

        self.ospfc1 = ['no ospf redistribute local']
        self.sp1.config_SP_OSPF(self.ospfc1)

    def Config_VRs_static_SP1lo0_sameSub(self):
        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.vra6_g5), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.sp1_lan2), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.vra8_g5), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.sp1_lan2), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def Delete_VRs_static_SP1lo0_sameSub(self):
        self.ospf6 = ["config t", (("no ip route %s 255.255.255.255")) % self.sp1lo0, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("no ip route %s 255.255.255.255")) % self.sp1lo0, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("no ip route %s 255.255.255.255")) % self.sp1lo0, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("no ip route %s 255.255.255.255")) % self.sp1lo0, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def Config_VRs_static_lan2(self):
        self.ospf6 = ["config t", (("ip route %s 255.255.255.0 %s")) % (self.lan2_zero, self.vra6_g5), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("ip route %s 255.255.255.0 %s")) % (self.lan2_zero, self.vra8_g3), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("ip route %s 255.255.255.0 %s")) % (self.lan2_zero, self.sp1_lan2), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def Delete_Vrs_static_lan2(self):
        self.ospf6 = ["config t", (("no ip route %s 255.255.255.255")) % self.lan2_zero, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("no ip route %s 255.255.255.255 ")) % self.lan2_zero, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[3]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("no ip route %s 255.255.255.0 ")) % self.lan2_zero, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("no ip route %s 255.255.255.255 ")) % self.vr16static, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[5]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def Config_VR7_static_SP1lo0_40(self):
        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.vra2_g4), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.sp1_lan0), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.vra2_g4), "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def delete_VR7_static_SP1lo0_40(self):
        self.ospf6 = ["config t", (("no ip route %s 255.255.255.255")) % self.sp1lo0, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[2]['vr_sess'].execute(x)
            self.step.genInfo(rt6)
        self.ospf6 = ["config t", (("no ip route %s 255.255.255.255")) % self.sp1lo0, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[1]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

        self.ospf6 = ["config t", (("no ip route %s 255.255.255.255")) % self.sp1lo0, "exit"]
        for x in self.ospf6:
            rt6 = self.out1 = self.vrs[0]['vr_sess'].execute(x)
            self.step.genInfo(rt6)

    def take_smallestMetric(self, ipa, interf, x=0):
        oput1 = self.spsessions[x].execute('sh subnet debug lookup route %s' % ipa)
        oput2 = oput1.split('\n')
        self.step.genInfo(json.dumps(oput2, indent=4))
        for x in oput2:
            m1 = re.search(r'intf: (\w+)', x)
            if m1 is not None:
                self.step.genInfo(" Value : %s" % m1.group(1))
                if m1.group(1) == interf:
                    self.step.genInfo(" The best route to destination is correct. ")
                else:
                    self.step.genInfo(" The best route to destination is Not correct. ")
                    raise AssertionError(" The best route to destination is Not correct. ")

    def VRs_delete_static(self, num, ipa, mask1):
        self.ospf6 = ["config t", "no ip route %s %s" % (ipa, mask1), "end"]
        for x in self.ospf6:
            if x.startswith('no'):
                self.step.genInfo(x)
            self.vrs[num]['vr_sess'].execute(x, timeout=90)

    def SP1_config_mgmt_VR2_VR15(self):
        self.step.genStep(" Config SP1 mgmt route to VR2.")
        self.ospfc1 = [(('ip route %s /32 %s lan2 1 0.0.0.0')) % (self.vr2lo0, self.vra6_g2)]
        self.sp1.config_SP_OSPF(self.ospfc1)

        self.step.genStep(" Config SP1 mgmt route to VR15.")
        self.ospfc1 = [(('ip route %s /32 %s lan2 1 0.0.0.0')) % (self.vr15lo0, self.vra6_g2)]
        self.sp1.config_SP_OSPF(self.ospfc1)

    def VR7_ospf_Loopback_40(self):
        self.ospfc = ['no interface lan2 shut', 'interface lan1 shutdown', 'interface lan2 shutdown']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = [(('ip route %s /32 %s lan0 1 0.0.0.0')) % (self.vr7lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" VR6 config static to SP1 lo0.")
        self.ospfvr7 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.vra2_g4), "exit"]
        for x in self.ospfvr7:
            self.out1 = self.vrs[0]['vr_sess'].execute(x)

        self.step.genStep(" VR2 config static to SP1 lo0.")
        self.ospfvr7 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.sp1_lan0), "exit"]
        for x in self.ospfvr7:
            self.out1 = self.vrs[1]['vr_sess'].execute(x)

        self.step.genStep(" VR7 config static to SP1 lo0.")
        self.ospfvr7 = ["config t", (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.vra6_g4), "exit"]
        for x in self.ospfvr7:
            self.out1 = self.vrs[2]['vr_sess'].execute(x)

    def VR7_SP1_interf_40(self):
        self.ospfc = ['interface lan2 shut', 'interface lan1 shutdown', 'no interface lan0 shutdown']
        self.sp1.config_SP_OSPF(self.ospfc)

    def SP1_sameSub_70(self):
        self.ospfc = ['no interface lan2 shut', 'interface lan1 shutdown', 'interface lan0 shutdown']
        self.sp1.config_SP_OSPF(self.ospfc)

    def SP1_diffNH_60(self):
        self.ospfc = ['no interface lan2 shut', 'interface lan1 shutdown', 'interface lan0 shutdown']
        self.sp1.config_SP_OSPF(self.ospfc)

    def VR16_defaultRoute_and_redis(self):
        self.ospfvr7 = [
            "config t",
            (("ip route %s 255.255.255.255 %s")) % (self.sp1lo0, self.vra6_g4),
            "exit"
        ]
        for x in self.ospfvr7:
            self.out1 = self.vrs[5]['vr_sess'].execute(x)

    def SP1_defaultRoute_71(self):
        self.ospfc = [
            'no interface lan0 shut',
            'no interface lan1 shutdown',
            'no interface lan2 shutdown'
        ]
        self.sp1.config_SP_OSPF(self.ospfc)

    def config_VR6Loopback_SP1Lan0_ibgp(self):
        self.vr2cli = [
            "config t",
            "router bgp 120",
            "bgp router-id %s" % self.vra6routerid,
            "neighbor %s remote-as 120" % self.sp1_lan0,
            "neigh %s soft-reconfiguration inbound" % self.sp1_lan0,
            "exit",
            "exit"
        ]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'bgp disable',
            'ospf disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vr6lo0, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vr6lo0)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr6lo0, 0)

        self.step.genStep("Verify SP1 Lan0, VRA6 iBGP is established ")
        for x in range(5):
            time.sleep(10)
            bgpup = self.sp1.verifyBGPPeerState(self.vr6lo0)
            if bgpup == 1:
                self.step.genInfo(' == SP1 Lan0 ibgp with VRA6 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan0 ibgp with VRA6 is NOT up. ==')
                assert_equal(bgpup, '1')

    def config_VR6Loopback_SP1Lan0_ibgp_1(self):
        self.vr2cli = [
            "config t",
            "router bgp 120",
            "bgp router-id %s" % self.vra6routerid,
            "neighbor %s remote-as 120" % self.sp1_lan0,
            "neigh %s soft-reconfiguration inbound" % self.sp1_lan0,
            "exit",
            "exit"
        ]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'bgp disable',
            'ospf disable',
            'bgp router-id %s' % self.sp1routerid,
            'bgp asn 120',
            'bgp neighbor %s remote-as 120 %s' % (self.vr6lo0, self.peer_type_keyword),
            'ospf enable',
            'bgp enable'
        ]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vr6lo0)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vr6lo0, 0)

        self.step.genStep("Verify SP1 Lan0, VRA6 iBGP is established ")
        for x in range(5):
            time.sleep(10)
            bgpup = self.sp1.verifyBGPPeerState(self.vr6lo0)
            if bgpup == 1:
                self.step.genInfo(' == SP1 Lan0 ibgp with VRA6 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan0 ibgp with VRA6 is NOT up. ==')
                # assert_equal(bgpup, '1')
        return bgpup

    def config_VR2Reach_SPLan0_VR6Loopback(self):
        self.vr2cli = [
            "config t",
            (("ip route %s 255.255.255.255 %s")) % (self.vr6lo0, self.vra6_g5),
            "exit"
        ]
        for x in self.vr2cli:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)

    def config_VR6_multipleStatic_diffNextHop(self):
        self.vr2cli = [
            "config t",
            (("ip route %s 255.255.255.255 %s")) % (self.vr6static, self.tga3_eth1),
            "exit"
        ]
        for x in self.vr2cli:
            rt1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(rt1)
        self.vr2cli = [
            "config t",
            (("ip route %s 255.255.255.255 %s")) % (self.vr6static2, self.vra2_g4),
            (("ip route %s 255.255.255.255 %s")) % (self.vr6static3, self.vra7_g4),
            "exit"
        ]
        for x in self.vr2cli:
            rt1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(rt1)
        self.vr2cli = [
            "config t",
            (("ip route %s 255.255.255.255 %s")) % (self.vr6static4, self.vra4_g5),
            (("ip route %s 255.255.255.255 %s")) % (self.vr6static5, self.tga3_eth1),
            "exit"
        ]
        for x in self.vr2cli:
            rt2 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(rt2)

    def VR6_redis_Connect_MultiStatic_to_SP1(self):
        self.vr2cli = [
            "config t",
            ("access-list 20 deny host " + lab_credentials.get('ip_0515')),
            ("access-list 20 deny " + lab_credentials.get('ip_0449') + (" 0.0.255.255")),
            ("access-list 20 deny " + lab_credentials.get('ip_2882') + (" 0.255.255.255")),
            "access-list 20 permit any",
            "exit"
        ]
        for x in self.vr2cli:
            self.a1 = self.vrs[0]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.a1)

        self.vr2cli = [
            "config t",
            "route-map nomgmt permit 10",
            "match ip address 20",
            "exit",
            "exit"
        ]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.vr2cli = [
            "config t",
            "router bgp 120",
            "neighbor %s route-map nomgmt out" % self.sp1_lan0,
            "neighbor %s distribute-list 20 out" % self.sp1_lan0,
            "redistribute connect",
            "redistribute static",
            "exit",
            "exit"
        ]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def Config_VR16_SP1_ibgp_reg(self):
        self.step.genStep(" SP1 config ibgp with VR16. ")
        self.ospfc = ["bgp enable", "bgp neighbor %s remote-as 120 %s" % (self.vrc16_g4, self.peer_type_keyword)]
        if self.beyond_9200:
            self.ospfc.append('no bgp segment 0 neighbor %s single-hop' % self.vrc16_g4)
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vrc16_g4, 0)
        self.step.genStep(" VR16 config ibgp with SP1. ")
        self.vr2cli = [
            "config t",
            "router bgp 120",
            "bgp router-id %s" % self.vrc16routerid,
            "neighbor %s remote-as 120" % self.sp1_lan2,
            "neigh %s soft-reconfiguration inbound" % self.sp1_lan2,
            "exit",
            "exit"
        ]
        for x in self.vr2cli:
            self.out1 = self.vrs[3]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(self.out1)
        for x in range(2):
            time.sleep(5)
            bgpup1 = self.sp1.verifyBGPPeerState(self.vrc16_g4)
            self.step.genInfo("The value: %s" % bgpup1)
            if bgpup1 == 1:
                self.step.genInfo(' == SP1 Lan2 Ibgp with VR16 is UP.')
                break
            else:
                self.step.genInfo('== SP1 Lan2 Ibgp with VR16 is NOT up. ==')
                # assert_equal(bgpup1, '1')
        return bgpup1

    def __original_AD_values(self):
        self.original_AD_values()

    def create_30_routes(self):
        self.vr2cli = ["config t"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)
        for x in range(30):
            self.me1 = "2.1.1.%s" % x
            self.vr2cli = [(("ip route %s 255.255.255.255 %s")) % (self.me1, self.tga3_eth1)]
            for y in self.vr2cli:
                self.vrs[0]['vr_sess'].execute(y, timeout=180)
        self.vr2cli = ["exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def delete_30_routes(self):
        self.vr2cli = ["config t"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)
        for x in range(30):
            self.me1 = "2.1.1.%s" % x
            self.vr2cli = [(("no ip route %s 255.255.255.255 ")) % self.me1]
            for y in self.vr2cli:
                self.vrs[0]['vr_sess'].execute(y, timeout=180)
        self.vr2cli = ["exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def config_30routes_prefixList(self):
        self.vr2cli = ["config t"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)
        for x in range(30):
            self.me1 = "2.1.1.%s/32" % x
            self.vr2cli = ["ip prefix-list 30routes1 permit %s " % self.me1]
            for y in self.vr2cli:
                self.vrs[0]['vr_sess'].execute(y, timeout=180)
        self.vr2cli = ["exit"]
        for x in self.vr2cli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

    def get_SP_version(self, x=0):
        ver = 0
        self.out1 = self.spsessions[x].execute('show version concise')
        self.step.genInfo(self.out1)
        m1 = re.search(r'VXOA 8.2', self.out1)
        if m1 is not None:
            ver = 1
            self.step.genInfo(" ver = 1, it is VXOA 8.2")
            return ver
        else:
            self.step.genInfo(" ver = 0, it is NOT VXOA 8.2 ")
            return ver

    def cleanup_static_routes_from_SP(self):
        for sp, sp_session in enumerate(self.spsessions):
            self.step.genInfo("Clean Up static routes from SP: %s" % self.sp_name[sp])
            applianceCliToShell(sp_session)
            ret_subnet = sp_session.execute('sc sh run | grep subnet | grep metric', timeout=60)
            logging.info("ret_subnet: %s" % ret_subnet)
            applianceShellToCli(sp_session)
            no_sn_cmd = []
            if ret_subnet:
                ret_rows = ret_subnet.splitlines()
                for line in ret_rows:
                    sn_cmd = str(line.strip().split('interface')[0]).strip()
                    no_sn_cmd.append('no %s' % sn_cmd)
            if len(no_sn_cmd) > 0:
                logging.info("no_sn_cmd: %s" % no_sn_cmd)
                list(map(lambda x: sp_session.execute(x, timeout=60), no_sn_cmd))

    def cleanup_SP1_static_routes(self):
        # self.out1 = self.spsessions[0].execute('no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra2_g2))
        # self.out1 = self.spsessions[0].execute('no subnet %s nexthop %s' % (self.tga2Eth1_with_zero, self.vra2_g2))
        # self.out1 = self.spsessions[0].execute('no subnet %s nexthop %s' % (self.tga3Eth1_with_zero, self.vra2_g2))
        # self.out1 = self.spsessions[0].execute('no subnet %s nexthop %s' % (self.tga4Eth1_with_zero, self.vra2_g2))
        # self.out1 = self.spsessions[0].execute('no subnet %s nexthop %s' % (self.vra6g6_with_zero, self.vra2_g2))
        # self.out1 = self.spsessions[0].execute('no subnet %s nexthop %s' % (self.vra6g5_with_zero, self.vra2_g2))
        # self.out1 = self.spsessions[0].execute('no subnet %s nexthop %s' % (self.vra6g4_with_zero, self.vra2_g2))
        # self.out1 = self.spsessions[0].execute('no subnet %s nexthop %s' % (self.vra7g4_with_zero, self.vra2_g2))
        # self.out1 = self.spsessions[0].execute('no subnet %s nexthop %s' % (self.vra6g5_with_zero, self.vra6_g2))
        # self.out1 = self.spsessions[0].execute('no subnet %s nexthop %s' % (self.tga1Eth1_with_zero, self.vra6_g2))
        self.cleanup_static_routes_from_SP()

        self.ospfc = ['no ip route %s /24 %s' % (self.vra6g5_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /24 %s' % (self.vrc16g4_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr6static, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr6lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        # self.ospfc = [ 'no ip route %s /32 %s' % (self.vr6lo0, self.vra2_g2)]
        # self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr7lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr15lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr15lo0, self.vra6_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr2lo0, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        self.ospfc = ['no ip route %s /32 %s' % (self.vr2lo0, self.vra6_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

    def cleanup_SP1_bgpConfig(self):
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        # self.__original_AD_values()
        self.out1 = self.spsessions[0].execute('bgp disable')
        self.out1 = self.spsessions[0].execute('ospf disable')
        self.out1 = self.spsessions[0].execute('bgp asn 120')
        self.out1 = self.spsessions[0].execute("bgp router-id %s" % self.sp1routerid)
        self.cleanupBGPOSPFFromSP(sp_idx=0, rm_type='both')

        self.out1 = self.spsessions[1].execute('bgp disable')
        self.out1 = self.spsessions[0].execute('ospf disable')
        self.out1 = self.spsessions[1].execute('bgp asn 120')
        self.out1 = self.spsessions[1].execute("bgp router-id %s" % self.sp2routerid)
        self.cleanupBGPOSPFFromSP(sp_idx=1, rm_type='both')

        self.ospfc = [
            'system auto-subnet add-local-lan enable',
            'system auto-subnet add-local-wan enable'
        ]
        self.sp1.config_SP_OSPF(self.ospfc)

        if not self.beyond_821x:
            self.ospfc = [
                'system auto-subnet bgp-redistribute enable',
                'no bgp redistribute ospf'
            ]
            self.sp1.config_SP_OSPF(self.ospfc)
        else:
            self.custom_rtmap_to_subsh = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit'
            ]
            self.sp1.config_SP_OSPF(self.custom_rtmap_to_subsh)
            self.step.genInfo(" Clean up all custom bgp outbound route-map *_out ")
            self.sp1.cleanupCustomBGPOutboundRouteMapOnSP(set_sp=0)

        self.step.genInfo(" ************** VERSION NUMBER ********************* ")
        self.ospfc = ['show version concise']
        self.version = self.sp1.config_SP_OSPF(self.ospfc)
        self.step.genInfo(" ************** VERSION NUMBER ********************* ")

        self.spsessions[0].execute('no ip route %s /24 %s' % (self.vra6g4_zero, self.vra2_g2))
        self.spsessions[0].execute('no ip route %s /24 %s' % (self.vra6g5_zero, self.vra4_g2))
        self.spsessions[0].execute('no ip route %s /24 %s' % (self.vra2g5_zero, self.vra4_g2))
        self.spsessions[0].execute('no ip route %s /24 %s' % (self.vra7g7_zero, self.vra7_g2))
        self.spsessions[0].execute('no ip route %s /24 %s' % (self.vra7g4_zero, self.vra2_g2))
        self.spsessions[0].execute('no ip route %s /24 %s' % (self.vrc16g4_zero, self.vra7_g2))
        self.spsessions[0].execute('no ip route %s /24 %s' % (self.vrb15g4_zero, self.vra8_g2))

        self.spsessions[0].execute('no ip route %s /32 %s' % (self.vr6lo0, self.vra2_g2))
        self.spsessions[0].execute('no ip route %s /32 %s' % (self.vr7lo0, self.vra2_g2))

        # self.spsessions[0].execute('no subnet <redacted-ip>/0 nexthop <redacted-ip>')
        for x in range(2):
            self.spsessions[0].execute('no subnet %s/0 nexthop %s' % (self.vra6g5_zero, self.vra2_g2))

    def __cleanup_Overlay(self, ol):
        self.ol = ol
        # get how many appliance and get the appliances are for this test case
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # self.step.genInfo("THE LIST OF APPLIANCES: ")
        # self.step.genInfo(json.dumps(appliances, indent=4))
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
        # self.step.genInfo(json.dumps(ols, indent=4))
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

    def __configOrchIP(self):
        for sp, name in enumerate(self.sp_name):
            self.step.genStep("Set Orchestrator ip address")
            gms_json = {
                str(self.gms_ip): {
                    "self": str(self.gms_ip),
                    "ssl_enabled": True,
                    "keepalive_count": 1,
                    "port": 443
                }
            }
            ret = appliancePostBySp(RestURL.GMS_REACHABILITY, gms_json, self.sps[sp])
            self.step.genInfo(ret)

    def __buildOverlay(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        # self.step.genInfo(json.dumps(appliances, indent=4))
        self.step.genInfo("Add below check to make sure appliances have been added to gms before add/apply overlay")
        assert_equal(len(appliances), 3)
        # Moved before the renameInterfaceLabels method to remove the default overlays.
        self.step.genStep('GMS remove Apply Overlay')
        self.gmsrest.removeApplyOverlay()
        self.step.genStep('GMS remove Overlay')
        self.gmsrest.delOverlays()
        self.step.genStep('GMS rename Interface Labels')
        self.gmsrest.renameInterfaceLabels()
        # self.step.genStep('GMS remove Apply Overlay')
        # self.gmsrest.removeApplyOverlay()
        # self.step.genStep('GMS remove Overlay')
        # self.gmsrest.delOverlays()
        self.step.genStep('GMS Push labels')
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.gmsrest.pushLabels()
        time.sleep(15)

        self.acl_name = "anything"
        self.ol = 'OTest7'
        self.original_AD_values()
        self.__configOrchIP()

        # self.sp1.remove_label()
        # self.sp2.remove_label()
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        # self.sp2.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])

        subnet_data = {
            "ipv4": [(lab_credentials.get('ip_3075') + "/24")],
            "ipv6": [(lab_credentials.get('ip6_0836') + "/16")],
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

        # self.__cleanup_Overlay(self.ol)
        deleteTunnel(self.spsessions, wait_time=20)

        # clean up bgp config from SP
        self.cleanup_SP1_bgpConfig()

        # clean up static routes from SPs
        self.cleanup_static_routes_from_SP()

        data = {
            "name": self.ol,
            "match": {
                "acl": self.acl_name
            },
            'boostTraffic': False,
            "overlayFallbackOption": 2,
            "wanPorts": {
                "primary": [1],
                "backup": []
            },
            "internetPolicy": {
                "policyList": ["backhaul_via_overlay", "local_breakout"],
                "localBreakout": {
                    "primary": ["2"],
                    "backup": []
                }
            }
        }
        self.ol_id = self.gmsrest.addOverlay(data)
        self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # self.step.genInfo("THE LIST OF APPLIANCES: ")
        # self.step.genInfo(json.dumps(appliances, indent=4))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['bgpreg-ecva', 'bgpreg-ecvb']]]
        self.gmsrest.addApplyOverlays(nepk=self.nepks_selected, overlayid=self.ol_id)

        # check overlay is up
        self.step.genStep(" CHECK OVERLAY IS UP. ")
        time.sleep(30)

        # self.flowHelp.verifyTunnelsUpCount(self.spsessions, 3, loops=40, interval=20, passthroughinclude=True)
        # self.flowHelp.verifyTunnelsUpCount([self.spsessions[0]], 4, loops=40, interval=20, passthroughinclude=True)
        # self.verifyTunnelsUpCount([self.spsessions[0]], 4, loops=40, interval=20, passthroughinclude=True)
        # self.verifyTunnelsUpCount([self.spsessions[1]], 3, loops=40, interval=20, passthroughinclude=True)
        # self.verifyTunnelsUpCount([self.spsessions[0]], 4, loops=40, interval=20, passthroughinclude=False)
        # self.verifyTunnelsUpCount([self.spsessions[1]], 3, loops=40, interval=20, passthroughinclude=False)

        ol_tn_cmd = 'sc sh tunnel summary | grep "Up -" | grep "bondedTunnel_" | wc -l'
        ul_tn_cmd = 'sc sh tunnel summary | grep "Up -" | grep "tunnel_" | wc -l'
        for sp, sp_sess in enumerate(self.spsessions):
            self.step.genStep("Verify tunnels on appliance: %s" % self.sp_name[sp])
            applianceCliToShell(sp_sess)
            # We should have at least one overlay tunnel bondedTunnel_# with Oper is 'Up -'
            ol_bt_cnt = 0
            for num in range(1, 30):
                ol_bt_cnt = sp_sess.execute(ol_tn_cmd, timeout=60)
                if int(ol_bt_cnt) >= 1:
                    break
                time.sleep(15)
            assert_true(int(ol_bt_cnt) >= 1)
            # We should have at least one underlay tunnel tunnel_# with Oper is 'Up -'
            ol_ut_cnt = 0
            for num in range(1, 30):
                ol_ut_cnt = sp_sess.execute(ul_tn_cmd, timeout=60)
                if int(ol_ut_cnt) >= 1:
                    break
                time.sleep(15)
            assert_true(int(ol_ut_cnt) >= 1)
            applianceShellToCli(sp_sess)

        # enable wan, lan subnet share in both SPs.
        self.ospfc = [
            'system auto-subnet add-local-lan enable',
            'system auto-subnet add-local-wan enable',
            'system auto-subnet enable'
        ]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.sp1.config_SP_OSPF(self.ospfc)

        if not self.beyond_821x:
            self.ospfc = ['system auto-subnet bgp-redistribute enable']
            self.sp2.config_SP_OSPF(self.ospfc)
        else:
            self.custom_rtmap_to_subsh = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit'
            ]
            self.sp2.config_SP_OSPF(self.custom_rtmap_to_subsh)

    def configSubnetSharedOutboundRouteMap821x(self, sp_sessions):
        if self.beyond_821x:
            for num, sess in enumerate(sp_sessions):
                self.step.genStep("Setup 'Redistribute routes to SD-WAN Fabric' to use rtmap: custom_rtmap_to_subsh")
                # By CLI with custom_rtmap_to_subsh
                int_cli = "/cn/routing/rtmap/config/map/custom_rtmap_to_subsh/map_type value string subshare-out"
                sess.execute('internal set modify - %s' % int_cli, timeout=60)
                sess.execute('rtmap custom_rtmap_to_subsh 10 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 10 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local')
                sess.execute('rtmap custom_rtmap_to_subsh 10 set setstr action:permit')
                sess.execute('rtmap custom_rtmap_to_subsh 20 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 20 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp')
                sess.execute('rtmap custom_rtmap_to_subsh 20 set setstr action:permit')
                sess.execute('rtmap custom_rtmap_to_subsh 30 comment ""')
                sess.execute('rtmap custom_rtmap_to_subsh 30 enable')
                sess.execute('rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf')
                sess.execute('rtmap custom_rtmap_to_subsh 30 set setstr action:permit')
                sess.execute('system auto-subnet route-map custom_rtmap_to_subsh outbound', timeout=60)
                sess.execute('wr m', timeout=60)

    def cleanupBGPOSPFFromSP(self, sp_idx=0, rm_type='both'):
        applianceCliToShell(self.spsessions[sp_idx])
        if rm_type in ['bgp', 'both']:
            self.step.genStep("Remove all exist bgp peers from appliance: %s" % self.sp_name[sp_idx])
            ret_bgp = self.spsessions[sp_idx].execute("sc sh run | grep remote-as", timeout=90)
            self.step.genInfo("ret_bgp: %s" % ret_bgp)
            if len(ret_bgp) > 0:
                no_nbr_cmd = ['bgp disable']
                nbr_cmd = ret_bgp.splitlines()
                for nbr in nbr_cmd:
                    no_nbr_cmd.append("no %s" % nbr.split('remote-as')[0].strip())
                self.step.genInfo("no_nbr_cmd: %s" % no_nbr_cmd)
                list(map(lambda x: self.spsessions[sp_idx].execute('sc %s' % x, timeout=90), no_nbr_cmd))
        if rm_type in ['ospf', 'both']:
            self.step.genStep("Remove all exist ospf interfaces from appliance: %s" % self.sp_name[sp_idx])
            ret_ospf = self.spsessions[sp_idx].execute("sc sh run | grep area", timeout=90)
            self.step.genInfo("ret_ospf: %s" % ret_ospf)
            if len(ret_ospf) > 0:
                no_nbr_cmd = ['ospf disable']
                nbr_cmd = ret_ospf.splitlines()
                for nbr in nbr_cmd:
                    no_nbr_cmd.append("no %s" % nbr.split('area')[0].strip())
                self.step.genInfo("no_nbr_cmd: %s" % no_nbr_cmd)
                list(map(lambda x: self.spsessions[sp_idx].execute('sc %s' % x, timeout=90), no_nbr_cmd))
        applianceShellToCli(self.spsessions[sp_idx])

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
        list(map(lambda y: self.vrs[0]['vr_sess'].execute(y), vrc4))

        vrc5 = ['config t', 'no router bgp 1000']
        list(map(lambda y: self.vrs[1]['vr_sess'].execute(y), vrc5))

        self.ospfc = [
            'no bgp graceful-restart enable',
            'no bgp asn 100',
            'no bgp 1000',
            'no bgp neighbor %s ' % self.crouter_vrrp_ip,
            'bgp disable'
        ]
        self.sp2.config_SP_OSPF(self.ospfc)

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()
