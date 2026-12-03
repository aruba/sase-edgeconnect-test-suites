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


class SystemVxoaAdminDistanceOSPF(FlowsHelpers, unittest.TestCase):
    # class SystemVxoaBGPGracefulRestart(TestCase):
    """
    Testbed is AdminDistanceBGPGracefulRestart
    Steps of this template:
    1) Cleanup appliance, config VR15 ospf wsystemVxoaAdminDistanceOSPFTempith ecvb, overlay between ecva and ecvb.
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
        self.spip1 = self.sps[0]["mgmt_addr"]
        self.spip2 = self.sps[1]["mgmt_addr"]

        self.beyond_821x = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0368')))
        self.step.genInfo('beyond_821x: %s' % self.beyond_821x)
        self.beyond_8303 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0372')))
        self.step.genInfo('beyond_8303: %s' % self.beyond_8303)
        self.beyond_9200 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0412')))
        self.step.genInfo('beyond_9200: %s' % self.beyond_9200)
        self.peer_type_keyword = 'branch' if not self.beyond_821x else ''
        self.init_internal_subnet = 0

        self.gmsrest = GmsRest()
        self.gms_ip = GmsTestGlobals.getGMSHost()['mgmt_addr']
        self.tn_mode = "ipsec_udp"
        self.step.genInfo('self.gms_ip: %s' % self.gms_ip)
        # self.flowHelp = FlowsHelpers()
        self.flowthings = Flowlib()

        self.tgs_name = ['tga1']
        self.tgs = createSpecificTgInfos(self.tgs_name, 'full')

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
        self.sprouterid = self.lan0 + '.100'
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
        self.vra2g2, self.vra2g2_zero = self.sp1.SPNetwork(self.tb_params['VR2-g2'])
        self.vra2g2_with_zero = self.vra2g2_zero + '/24'
        self.vra2g3, self.vra2g3_zero = self.sp1.SPNetwork(self.tb_params['VR2-g3'])
        self.vra2g3_with_zero = self.vra2g3_zero + '/24'
        self.step.genInfo("self.vra2g2: %s, self.vra2g2_zero: %s, self.vra2g2_with_zero: %s" % (
        self.vra2g2, self.vra2g2_zero, self.vra2g2_with_zero))
        self.step.genInfo("self.vra2g3: %s, self.vra2g3_zero: %s, self.vra2g3_with_zero: %s" % (
        self.vra2g3, self.vra2g3_zero, self.vra2g3_with_zero))
        self.vra2routerid = self.vra2g2 + '.100'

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
        self.vra6g2, self.vra6g2_zero = self.sp1.SPNetwork(self.tb_params['VR6-g2'])
        self.vra6g2_with_zero = self.vra6g2_zero + '/24'
        self.vra6g3, self.vra6g3_zero = self.sp1.SPNetwork(self.tb_params['VR6-g3'])
        self.vra6g3_with_zero = self.vra6g3_zero + '/24'
        self.step.genInfo("self.vra6g2: %s, self.vra6g2_zero: %s, self.vra6g2_with_zero: %s" % (
        self.vra6g2, self.vra6g2_zero, self.vra6g2_with_zero))
        self.step.genInfo("self.vra6g3: %s, self.vra6g3_zero: %s, self.vra6g3_with_zero: %s" % (
        self.vra6g3, self.vra6g3_zero, self.vra6g3_with_zero))
        self.vra6routerid = self.vra6g2 + '.100'

        self.vra7_g2 = self.tb_params['VR7-g2']
        self.step.genInfo("self.vra7_g2 = %s " % self.vra7_g2)
        self.vra7_g3 = self.tb_params['VR7-g3']
        self.step.genInfo("self.vra7_g3 = %s " % self.vra7_g3)
        self.vra7_g4 = self.tb_params['VR7-g4']
        self.step.genInfo("self.vra7_g4 = %s " % self.vra7_g4)
        self.vra7_g5 = self.tb_params['VR7-g5']
        self.step.genInfo("self.vra7_g5 = %s " % self.vra7_g5)
        self.vra7g2, self.vra7g2_zero = self.sp1.SPNetwork(self.tb_params['VR7-g2'])
        self.vra7g2_with_zero = self.vra7g2_zero + '/24'
        self.vra7g3, self.vra7g3_zero = self.sp1.SPNetwork(self.tb_params['VR7-g3'])
        self.vra7g3_with_zero = self.vra7g3_zero + '/24'
        self.vra7g5, self.vra7g5_zero = self.sp1.SPNetwork(self.tb_params['VR7-g5'])
        self.vra7g5_with_zero = self.vra7g5_zero + '/24'
        self.step.genInfo("self.vra7g2: %s, self.vra7g2_zero: %s, self.vra7g2_with_zero: %s" % (
        self.vra7g2, self.vra7g2_zero, self.vra7g2_with_zero))
        self.step.genInfo("self.vra7g3: %s, self.vra7g3_zero: %s, self.vra7g3_with_zero: %s" % (
        self.vra7g3, self.vra7g3_zero, self.vra7g3_with_zero))
        self.step.genInfo("self.vra7g5: %s, self.vra7g5_zero: %s, self.vra7g5_with_zero: %s" % (
        self.vra7g5, self.vra7g5_zero, self.vra7g5_with_zero))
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
        self.vra8routerid = self.vra8g2 + '.100'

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
        self.vrb11_g4 = self.tb_params['VR11-g4']
        self.step.genInfo("self.vrb11_g4 = %s " % self.vrb11_g4)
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
        self.vrb13_g4 = self.tb_params['VR13-g4']
        self.step.genInfo("self.vrb13_g4 = %s " % self.vrb13_g4)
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
        self.vrb15_g4 = self.tb_params['VR15-g4']
        self.step.genInfo("self.vrb15_g4 = %s " % self.vrb15_g4)
        self.vrb15g2, self.vrb15g2_zero = self.sp1.SPNetwork(self.tb_params['VR15-g2'])
        self.vrb15g2_with_zero = self.vrb15g2_zero + '/24'
        self.vrb15g3, self.vrb15g3_zero = self.sp1.SPNetwork(self.tb_params['VR15-g3'])
        self.vrb15g3_with_zero = self.vrb15g3_zero + '/24'
        self.vrb15g4, self.vrb15g4_zero = self.sp1.SPNetwork(self.tb_params['VR15-g4'])
        self.vrb15g4_with_zero = self.vrb15g4_zero + '/24'
        self.step.genInfo("self.vrb15g2: %s, self.vrb15g2_zero: %s, self.vrb15g2_with_zero: %s" % (
        self.vrb15g2, self.vrb15g2_zero, self.vrb15g2_with_zero))
        self.step.genInfo("self.vrb13g3: %s, self.vrb13g3_zero: %s, self.vrb13g3_with_zero: %s" % (
        self.vrb15g3, self.vrb15g3_zero, self.vrb15g3_with_zero))
        self.step.genInfo("self.vrb13g4: %s, self.vrb13g4_zero: %s, self.vrb13g4_with_zero: %s" % (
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

        self.tgb3_eth2 = self.tb_params['tgb3-eth2']
        self.step.genInfo("self.tgb3_eth2 = %s " % self.tgb3_eth2)
        self.tgb3Eth2, self.tgb3_eth2_zero = self.sp1.SPNetwork(self.tgb3_eth2)
        self.tgb3Eth2_with_zero = self.tgb3_eth2_zero + '/24'
        self.step.genInfo("self.tgb3Eth2: %s, self.tgb3_eth2_zero: %s, self.tgb3Eth2_with_zero: %s" % (
        self.tgb3Eth2, self.tgb3_eth2_zero, self.tgb3Eth2_with_zero))

        self.tgc1_eth1 = self.tb_params['tgc1-eth1']
        self.step.genInfo("self.tgc1_eth1 = %s " % self.tgc1_eth1)
        self.tgc1Eth1, self.tgc1_eth1_zero = self.sp1.SPNetwork(self.tgc1_eth1)
        self.tgc1Eth1_with_zero = self.tgc1_eth1_zero + '/24'
        self.step.genInfo("self.tgc1Eth1: %s, self.tgc1_eth1_zero: %s, self.tgc1Eth1_with_zero: %s" % (
        self.tgc1Eth1, self.tgc1_eth1_zero, self.tgc1Eth1_with_zero))

        self.vr_names = ["VR8", "VR15", "VR7"]
        self.vr8 = OSPF_VR_lib()
        self.vr15 = OSPF_VR_lib()
        self.vr7 = OSPF_VR_lib()

        self.init()

        if len(self.vr_names) > 0:
            self.vrs = createSpecificVRInfo(self.vr_names)

    def systemVxoaAdminDistanceOSPFTemp(self):
        # self.cleanup_ping()
        #self.__cleanup_overlay()
        # self.__original_AD_values()
        # self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        # self.sp2.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
        self.cleanup_static_routes_from_SP()
        self.__buildOverlay()

    def cleanup_ping(self):
        self.tgs[0]['tgsess'].execute("killall -9 ping")

    def __original_AD_values(self):
        self.sp1.resetAdminDistance()
        self.sp2.resetAdminDistance()
        self.sp1.resetSystemRedistribution(set_sp=0)
        self.sp2.resetSystemRedistribution(set_sp=1)

    def configOSPF_VR15_ecvb_and_VR15VR8(self):
        self.step.genStep(
            " Config ospf on VR8, VR8 ospf with VR7, VR8 ospf with VR15, VR8, VR7 learn %s from VR15." % self.tgb3Eth2_with_zero)
        self.vrs[0]['vr_sess'].execute("enable", timeout=180)
        self.vrs[0]['vr_sess'].execute("terminal length 0", timeout=180)

        vr8ospf = ['config t', 'router ospf 1', 'router-id %s' % self.vra8routerid,
                   (('network %s 0.0.0.255 area 0.0.0.0')) % self.vrb15g4_zero,
                   (('network %s 0.0.0.255 area 0.0.0.0')) % self.vra8g4_zero, 'exit', 'exit']
        for y in vr8ospf:
            self.vrs[0]['vr_sess'].execute(y, timeout=180)

        self.step.genStep(" Config prefix-list, routemap on VR15. Config ospf on VR15. ")
        self.vrs[1]['vr_sess'].execute("enable", timeout=180)
        self.vrs[1]['vr_sess'].execute("terminal length 0", timeout=180)
        self.tgb3Eth2_32 = self.tgb3_eth2 + '/32'
        rmap = [
            "config t",
            (("ip route %s 255.255.255.0 %s")) % (self.tgb3_eth2_zero, self.tgb3_eth1),
            "ip prefix-list for95-20 permit %s" % self.tgb3Eth2_with_zero,
            "route-map for95-20 permit 10",
            "match ip address prefix-list for95-20",
            "end"
        ]
        for x in rmap:
            self.vrs[1]['vr_sess'].execute(x, timeout=180)
        ospfcli = [
            "config t",
            "router ospf 1",
            "router-id %s" % self.vrb15routerid,
            (("network %s 0.0.0.255 area 0.0.0.0")) % self.vrb15g2_zero,
            (("network %s 0.0.0.255 area 0.0.0.0")) % self.vrb15g4_zero,
            "redistribute static subnet route-map for95-20",
            "end"
        ]
        for y in ospfcli:
            self.vrs[1]['vr_sess'].execute(y, timeout=180)

        count = 0
        while count < 10:
            time.sleep(10)
            ret = self.vrs[0]['vr_sess'].execute("show ip ospf neighbor", timeout=180)
            out2 = self.vr8.ShowIpOSPFNeighbor2(ret)
            for z in out2:
                m1 = re.search(r'%s' % self.vrb15routerid, z)
                if m1 != None:
                    m2 = re.search(r'FULL', z)
                    if m2 != None:
                        self.step.genInfo(" VR8 and VR15 ospf is established. ")
                        count = 100
                        break
            count = count + 1
        if count != 101:
            self.step.genInfo(" VR8 and VR15 ospf is Not established. ")
            raise AssertionError(" == VR8 and VR15 ospf is Not established. == ")

        self.step.genStep(" Config ospf on SP2. SP2 learns %s from VR15." % self.tgb3Eth2_with_zero)
        if not self.beyond_821x:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp'
            ]
        else:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
        self.sp2.config_SP_OSPF(self.ospfc1)

        if not self.beyond_821x:
            self.ospfc = [
                'bgp disable',
                'ospf disable',
                'ospf router-id %s' % self.sp2routerid,
                'ospf enable',
                'no ospf redistribute bgp',
                'no ospf redistribute local',
                'no ospf redistribute subnet-shared',
                (('ospf interface lan2 area 0.0.0.0'))
            ]
        else:
            self.ospfc = [
                "bgp disable",
                "ospf disable",
                "ospf router-id %s" % self.sp2routerid,
                'ospf enable',
                (("ospf interface lan2 area 0.0.0.0")),
                "rtmap custom_rtmap_to_ospf 10 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 20 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 30 set setstr action:deny"
            ]
        self.sp2.config_SP_OSPF(self.ospfc)

        self.step.genStep("Config SP redistribute ospf routes to peer.")
        if self.beyond_821x:
            # self.sp2.createRoutemapSub(self.sps[1], self.drive_data["rtmapname"][0], map_type="subshare-out",
            #                            action="permit")
            # self.spsessions[1].execute('system auto-subnet route-map %s outbound' % self.drive_data["rtmapname"][0])
            internal_set_cmd = "internal set modify - /cn/routing/rtmap/config/map/%s/map_type value string %s"
            self.custom_rtmap_to_subsh = [
                internal_set_cmd % ('custom_rtmap_to_subsh', 'subshare-out'),
                'rtmap custom_rtmap_to_subsh 10 comment ""',
                'rtmap custom_rtmap_to_subsh 10 enable',
                'rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local',
                'rtmap custom_rtmap_to_subsh 10 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 20 comment ""',
                'rtmap custom_rtmap_to_subsh 20 enable',
                'rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp',
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 comment ""',
                'rtmap custom_rtmap_to_subsh 30 enable',
                'rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'system auto-subnet route-map custom_rtmap_to_subsh outbound'
            ]
            self.sp1.config_SP_OSPF(self.custom_rtmap_to_subsh)
        else:
            self.ospfc = ['system auto-subnet ospf-redistribute enable']
            self.sp2.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP2, VRB15 ospf is established ")
        self.isup = self.sp2.ChkOSPFNeighbor_State_Loop(self.vrb15routerid)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vrb15routerid)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vrb15routerid)
            assert_equal(self.isup, 'yes')

    def configOSPF_VR8VR7(self):
        self.step.genStep(" Config ospf on VR8 and VR7 and check ospf establish. ")
        self.vrs[2]['vr_sess'].execute("enable", timeout=180)
        self.vrs[2]['vr_sess'].execute("terminal length 0", timeout=180)
        ospfcli = [
            "config t",
            "router ospf 1",
            "router-id %s" % self.vra7routerid,
            (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra8g4_zero,
            "exit",
            "exit"
        ]
        for x in ospfcli:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        count = 0
        while count < 10:
            time.sleep(10)
            ret = self.vrs[2]['vr_sess'].execute("show ip ospf neighbor", timeout=180)
            out2 = self.vr7.ShowIpOSPFNeighbor2(ret)
            for z in out2:
                m1 = re.search(r'%s' % self.vra8routerid, z)
                if m1 != None:
                    m2 = re.search(r'FULL', z)
                    if m2 != None:
                        self.step.genInfo(" VR8 and VR7 ospf is established. ")
                        count = 100
                        break
            count = count + 1
        if count != 101:
            self.step.genInfo(" VR8 and VR7 ospf is Not established. ")
            raise AssertionError(" == VR8 and VR7 ospf is Not established. == ")

    def check_VR8_VR7_hasThisRoute(self):
        self.step.genStep(" Try to find %s in VR7 " % self.tgb3Eth2_with_zero)
        self.count = 0
        for num in range(1, 20):
            time.sleep(10)
            ret = self.vrs[2]['vr_sess'].execute("show ip route ospf | inc %s" % self.tgb3Eth2_with_zero, timeout=180)
            self.step.genInfo(ret)
            if str(self.tgb3Eth2_with_zero) in str(ret):
                self.step.genInfo(" Found %s in VR7. " % self.tgb3Eth2_with_zero)
                self.count = 1
                break
        if self.count == 0:
            self.step.genInfo(" Not find %s in VR7 route table. " % self.tgb3Eth2_with_zero)
            raise AssertionError(" == Not find %s in VR7 route table. == " % self.tgb3Eth2_with_zero)

        self.step.genStep(" Try to find %s in VR8 " % self.tgb3Eth2_with_zero)
        self.count = 0
        for num in range(1, 20):
            time.sleep(10)
            ret = self.vrs[0]['vr_sess'].execute("show ip route ospf | inc %s" % self.tgb3Eth2_with_zero, timeout=180)
            self.step.genInfo(ret)
            if str(self.tgb3Eth2_with_zero) in str(ret):
                self.step.genInfo(" Found %s in VR8. " % self.tgb3Eth2_with_zero)
                self.count = 1
                break
        if self.count == 0:
            self.step.genInfo(" Not find %s in VR8 route table. " % self.tgb3Eth2_with_zero)
            raise AssertionError(" == Not find %s in VR8 route table. == " % self.tgb3Eth2_with_zero)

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

    def startOverlayManager(self):
        self.step.genStep("Config Overlay Manager Settings  tunnel to %s" % self.tn_mode)
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        if manager_data['settings'] == None or  manager_data['settings'] == {}:
            manager_data['enable'] = False
            manager_data['overwriteExistingTunnels'] = True
            manager_data['tunnelMode'] = "ipsec"
            manager_data['settings'] = {}
            setting = {
                "jitter": 0,
                "autoMtu": True,
                "dpdDelay": 300,
                "udpFlows": 256,
                "pfsgroup": "14",
                "lifetime": 360,
                "ipsecAntiReplayWindow": "1024",
                "udpDestinationPort": 4163,
                "ikeAuthenticationAlgorithm": "sha1",
                "dpdRetry": 5,
                "latency": 0,
                "selectedFastfail": 1,
                "autoMaxBandwidthEnabled": True,
                "authenticationAlgorithm": "sha1",
                "idStr": "",
                "dhgroup": "14",
                "fastfailWaitRtt": 5,
                "lossVal": 0,
                "dscp": "be",
                "selectedFec": "disable",
                "pfs": True,
                "ikeEncryptionAlgorithm": "default",
                "fecMinRatio": 0,
                "idType": "address",
                "lifebytes": 0,
                "admin": "up",
                "encryptionAlgorithm": "",
                "fecMaxRatio": 10,
                "mtu": 1600,
                "exchangeMode": "main",
                "mode": "ipsec_udp",
                "ikeLifetime": 360,
                "retryCount": 30,
                "fastfailWaitBase": 150,
                "reorderWait": 100
            }
            for i in range(1, 4):
                manager_data['settings'][str(i)] = setting
            ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)
            self.step.genInfo(ret)
            manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['settings']['1']['mode'] = "ipsec_udp"
        manager_data['settings']['2']['mode'] = "ipsec_udp"
        manager_data['settings']['3']['mode'] = "ipsec_udp"
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

    def __buildOverlay(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.step.genInfo("THE LIST OF APPLIANCES: ")
        self.step.genInfo(json.dumps(appliances, indent=4))
        self.step.genInfo("Add below check to make sure appliances have been added to gms before add/apply overlay")
        assert_equal(len(appliances), 3)

        self.acl_name = "anything"
        self.ol = 'OTest7'
        self.__original_AD_values()
        self.__configOrchIP()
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
        self.startOverlayManager()
        self.step.genStep('GMS Push labels')
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        #self.gmsrest.pushLabels()
        time.sleep(15)

        for sp, sp_sess in enumerate(self.spsessions):
            if_sp_all_interfaces_up = 1
            applianceCliToShell(sp_sess)
            ret_cnt = sp_sess.execute("sc sh interface brief | grep no | wc -l", timeout=60)
            # check and compare to 2 is because of the mgmt1 is down(Admin up: no, Link up: no)
            if int(ret_cnt) > 2:
                if_sp_all_interfaces_up = 0
            time.sleep(10)
            applianceShellToCli(sp_sess)
            # only do the admin up if sp all interfaces up is 0
            if if_sp_all_interfaces_up == 0:
                if sp == 0:
                    self.sp1.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])
                elif sp == 1:
                    self.sp2.AdminUpWan(['wan0', 'wan1', 'wan2', 'lan0', 'lan1', 'lan2'])

        if self.init_internal_subnet == 1:
            subnet_data = {
                "ipv4": [(lab_credentials.get('ip_2899') + "/16"), (lab_credentials.get('ip_3021') + "/16")],
                "ipv6": [(lab_credentials.get('ip6_0836') + "/16")],
                "nonDefaultRoutes": "false"
            }
        else:
            subnet_data = {
                "ipv4": [(lab_credentials.get('ip_0449') + "/8"), (lab_credentials.get('ip_3021') + "/16")],
                "ipv6": [(lab_credentials.get('ip6_0836') + "/16")],
                "nonDefaultRoutes": "true"
            }
        res = postGmsRestSession(GmsRestURL.GMS_INTERNALSUBNETS2, subnet_data)
        self.step.genInfo(res)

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
        # wanlabel = self.gmsrest.getWANLabels()
        # self.step.genInfo(wanlabel)

        # self.cleanup_Overlay(self.ol)
        deleteTunnel(self.spsessions)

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
        # self.step.genInfo(" THE OVERLAY ID: %s " % self.ol_id)
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        #self.step.genInfo("THE LIST OF APPLIANCES: ")
        #self.step.genInfo(json.dumps(appliances, indent=4))
        self.nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['bgpreg-ecva', 'bgpreg-ecvb']]]
        self.gmsrest.addApplyOverlays(nepk=self.nepks_selected, overlayid=self.ol_id)

        # check overlay is up
        self.step.genStep(" CHECK OVERLAY IS UP. ")
        time.sleep(30)

        # self.flowHelp.verifyTunnelsUpCount(self.spsessions, 3, loops=40, interval=20, passthroughinclude=True)
        # self.flowHelp.verifyTunnelsUpCount([self.spsessions[0]], 4, loops=40, interval=20, passthroughinclude=True)
        # self.verifyTunnelsUpCount([self.spsessions[0]], 2, loops=40, interval=20, passthroughinclude=False)
        # self.verifyTunnelsUpCount([self.spsessions[1]], 2, loops=40, interval=20, passthroughinclude=False)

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

        if self.beyond_821x:
            self.ospfc = ['rtmap custom_rtmap_to_subsh 20 set setstr action:permit']
        else:
            self.ospfc = ['system auto-subnet bgp-redistribute enable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp2.config_SP_OSPF(self.ospfc)

        # create static route to self.tga1_eth1 in SP1 and advertize to SP2
        self.sp1.configStaticRouteOnSP(self.tga1Eth1_with_zero, self.vra2_g2, 'enable', 'disable', 'disable', 6, 0)

    def cleanup_Overlay(self, ol=''):
        if ol == '':
            ol = self.ol
        else:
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

    def Config_EBGP_VR7_SP1(self):
        self.step.genStep(" Config eBGP peer in SP1 lan2 and VR7. ")
        self.step.genStep("Config VR7 eBGP")

        self.vrs[2]['vr_sess'].execute("enable", timeout=180)
        self.vrs[2]['vr_sess'].execute("terminal length 0", timeout=180)

        out1 = self.vrs[2]['vr_sess'].execute("show run", timeout=180)
        self.vrs[2]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[2]['vr_sess'].execute(v1, timeout=180)
        self.vrs[2]['vr_sess'].execute('end', timeout=180)

        vrc1 = ['config t', 'router bgp 1000', 'router-id %s' % self.vra7routerid,
                'neighbor %s remote-as 100' % self.sp1_lan2, 'neighbor %s soft-reconfiguration inbound' % self.sp1_lan2, \
                'redistribute ospf 1 match external 2', 'exit', 'exit']
        for x in vrc1:
            self.vrs[2]['vr_sess'].execute(x, timeout=180)

        lst1 = ['copy running-config startup-config', '\r']
        for x in lst1:
            o1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(o1)

        vr_bgp_cfg = self.vrs[2]['vr_sess'].execute('sh run | sec router bgp', timeout=180)
        self.step.genInfo(vr_bgp_cfg)

        self.step.genStep("Config EBGP VR7 with SP1 Lan2.")
        self.step.genInfo("Config eBGP peer in SP2 and verify the eBGP peer is established.")

        self.ospfc = ['bgp disable', 'ospf disable', 'bgp asn 100',
                      'bgp neighbor %s remote-as 1000 %s' % (self.vra7_g2, self.peer_type_keyword),
                      'bgp router-id %s' % self.sprouterid, 'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra7_g2, 0)

        self.step.genStep("Verify SP1, VR7 eBGP is established ")
        bgpup = self.sp1.verifyBGPPeerState(self.vra7_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP1 ebgp with VR7 is UP.')
        else:
            self.step.genInfo('== SP1 ebgp with VR7 is NOT up. ==')
            assert_equal(bgpup, '1')

    def Delete_EBGP_VR7_SP1(self):
        out1 = self.vrs[2]['vr_sess'].execute("show run", timeout=180)
        self.vrs[2]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[2]['vr_sess'].execute(v1, timeout=180)
        self.vrs[2]['vr_sess'].execute("end", timeout=180)

        vrc1 = ['config t', 'no router bgp 1000', 'exit']
        for x in vrc1:
            o1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = ['no bgp neighbor %s' % self.vra7_g2, 'no bgp asn 100', 'bgp disable']
        self.sp1.config_SP_OSPF(self.ospfc)

    def Config_iBGP_VR7_SP1(self):
        self.step.genStep(" Config iBGP peer in SP1 lan2 and VR7. ")
        self.step.genStep("Config VR7 iBGP")

        self.vrs[2]['vr_sess'].execute("enable", timeout=180)
        self.vrs[2]['vr_sess'].execute("terminal length 0", timeout=180)

        out1 = self.vrs[2]['vr_sess'].execute("show run", timeout=180)
        self.vrs[2]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[2]['vr_sess'].execute(v1, timeout=180)
        self.vrs[2]['vr_sess'].execute("end", timeout=180)

        vrc1 = ['config t', 'router bgp 100', 'router-id %s' % self.vra7routerid,
                'neighbor %s remote-as 100' % self.sp1_lan2, 'neighbor %s soft-reconfiguration inbound' % self.sp1_lan2, \
                'redistribute ospf 1 match external 2', 'exit', 'exit']
        for x in vrc1:
            o1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)
            # self.step.genInfo(o1)

        lst1 = ['copy running-config startup-config', '\r']
        for x in lst1:
            o1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)
            self.step.genInfo(o1)

        self.sp1.configStaticRouteOnSP(self.vra7g5_with_zero, self.vra7_g2, 'disable', 'disable', 'disable', 9, 0)

        self.step.genStep("Config iBGP VR7 with SP1 Lan2.")
        self.step.genInfo("Config iBGP peer in SP2 and verify the iBGP peer is established.")

        self.ospfc = ['bgp disable', 'ospf disable', 'bgp asn 100',
                      'bgp neighbor %s remote-as 100 %s' % (self.vra7_g2, self.peer_type_keyword), 'bgp enable']
        self.sp1.config_SP_OSPF(self.ospfc)
        self.sp1.configRouteMapOnSP(self.vra7_g2, 0)

        self.step.genStep("Verify SP1, VR7 eBGP is established ")
        bgpup = self.sp1.verifyBGPPeerState(self.vra7_g2)
        if bgpup == 1:
            self.step.genInfo(' == SP1 ebgp with VR7 is UP.')
        else:
            self.step.genInfo('== SP1 ebgp with VR7 is NOT up. ==')
            assert_equal(bgpup, '1')

    def Delete_iBGP_VR7_SP1(self):
        out1 = self.vrs[0]['vr_sess'].execute("show run", timeout=180)
        self.vrs[0]['vr_sess'].execute("config t", timeout=180)
        m1 = re.search(r'router bgp \d+', out1)
        if m1 != None:
            self.step.genInfo("Match BGP")
            self.step.genInfo(m1.group())
            v1 = 'no ' + m1.group()
            self.step.genInfo(v1)
            self.vrs[0]['vr_sess'].execute(v1, timeout=180)
        self.vrs[0]['vr_sess'].execute("end", timeout=180)

        vrc1 = ['config t', 'no router bgp 100', 'exit']
        for x in vrc1:
            o1 = self.vrs[2]['vr_sess'].execute(x, timeout=180)

        self.ospfc = [
            'no bgp neighbor %s remote-as 100 %s' % (self.vra8_g2, self.peer_type_keyword),
            'no bgp asn 100',
            'bgp disable'
        ]
        self.sp1.config_SP_OSPF(self.ospfc)

    def Check_SP2_has_route(self):
        found = 0
        self.step.genStep(" Check destination route %s is in SP2 route table" % self.tgb3Eth2_with_zero)
        for x in range(12):
            self.step.genInfo(" ======================================================= ")
            # self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp2.Show_Subnet_Dump(self.tgb3Eth2_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP2 subnet route table " % self.tgb3Eth2_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP2 subnet route table " % self.tgb3Eth2_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP2 subnet route table " % self.tgb3Eth2_with_zero)
            raise AssertionError(" == Not find %s in SP2 subnet route table " % self.tgb3Eth2_with_zero)

    def Check_SP1_has_route(self):
        found = 0
        self.step.genStep(" Check destination route %s is in SP1 route table" % self.tgb3Eth2_with_zero)
        for x in range(24):
            self.step.genInfo(" ======================================================= ")
            # self.step.genInfo('X value: %s' % x)
            time.sleep(10)
            flag1 = self.sp1.Show_Subnet_Dump(self.tgb3Eth2_with_zero)
            self.step.genInfo(flag1)
            if flag1 == 1:
                self.step.genInfo(" Found %s in SP1 subnet route table " % self.tgb3Eth2_with_zero)
                found = 1
                break
            else:
                self.step.genInfo(" Not find %s in SP1 subnet route table " % self.tgb3Eth2_with_zero)
        if found == 0:
            self.step.genInfo(" CAN NOT FIND %s in SP1 subnet route table " % self.tgb3Eth2_with_zero)
            raise AssertionError(" == Not find %s in SP1 subnet route table " % self.tgb3Eth2_with_zero)

    def Get_SP1_route_source(self, ipaddress):
        flag1 = "no"
        self.step.genInfo("ipaddress :%s" % ipaddress)
        rtn1 = self.sp1.getSubnetTable()
        # self.step.genInfo(json.dumps(rtn1, indent=4))
        num = rtn1["RouteTotalNumber"]
        self.step.genInfo("num: %s" % num)
        for x in range(int(num)):
            if rtn1[x]["IP"] == ipaddress:
                self.step.genInfo("  =====================================  ")
                self.step.genInfo(rtn1[x]["Details_A"])
                # self.step.genInfo(rtn1[x]["Details_B"])
                m1 = re.search(r'LRN_SPS', rtn1[x]["Details_A"])
                if m1 != None:
                    self.step.genInfo("SP1 learns %s from SP2." % self.tgb3Eth2_with_zero)
                    flag1 = "yes"
                    break
        if flag1 == "no":
            self.step.genInfo(" SP1 has %s but source is not from SP2." % self.tgb3Eth2_with_zero)
            raise AssertionError(" ==  SP1 %s source is not from SP2.  ==" % self.tgb3Eth2_with_zero)

    def SP1_multiSameRoute_EBGP(self):
        self.step.genStep(" In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share. ")

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.config_SP_OSPF(self.ospfc1)
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
            self.sp1.config_SP_OSPF(self.ospfc1)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS metric number. ")
        ebgpmetric = self.SP1_has_EBGP_route()

        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
        self.step.genInfo(json.dumps(lst1, indent=4))
        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        # self.step.genInfo(json.dumps(adinfo, indent=4))

        self.step.genStep(" SP1 should not advertise ebgp to SP2, because ebgp AD is 25, LRN_SPS AD is 20. ")
        if adinfo["OSPF-REM"] == adinfo["EBGP"]:
            self.step.genInfo(" EBGP metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out ebgp to remote SP or it may not send out ebgp to remote SP.")
                raise AssertionError(" ebgp ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
                self.SP2_hasNORoute_from_SP1()
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the ebgp as the best and will advertise to remote side.")
                self.SP2_hasRoute_from_SP1()
        elif adinfo["OSPF-REM"] < adinfo["EBGP"]:
            self.step.genInfo(
                " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct.")
            self.SP2_hasNORoute_from_SP1()
            self.step.genInfo(
                " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct.")
        elif adinfo["OSPF-REM"] > adinfo["EBGP"]:
            self.step.genInfo(" SP1 picks the ebgp as the best and will advertise to remote side.")
            self.SP2_hasRoute_from_SP1()

    def SP1_multiSameRoute_EBGP_changeSubnetshareMetric_to10_changeEBGPAD_to20(self):
        self.step.genStep("In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share.")
        if self.beyond_821x:
            internal_set_cmd = "internal set modify - /cn/routing/rtmap/config/map/%s/map_type value string %s"
            self.custom_rtmap_to_subsh = [
                internal_set_cmd % ('custom_rtmap_to_subsh', 'subshare-out'),
                'rtmap custom_rtmap_to_subsh 10 comment ""',
                'rtmap custom_rtmap_to_subsh 10 enable',
                'rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local',
                'rtmap custom_rtmap_to_subsh 10 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 20 comment ""',
                'rtmap custom_rtmap_to_subsh 20 enable',
                'rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp',
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 comment ""',
                'rtmap custom_rtmap_to_subsh 30 enable',
                'rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'system auto-subnet route-map custom_rtmap_to_subsh outbound'
            ]
            self.sp1.config_SP_OSPF(self.custom_rtmap_to_subsh)

            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')

            self.custom_rtmap_to_ospf = [
                'no rtmap custom_rtmap_to_ospf',
                internal_set_cmd % ('custom_rtmap_to_ospf', 'ospf-out'),
                'rtmap custom_rtmap_to_ospf 10 comment ""',
                'rtmap custom_rtmap_to_ospf 10 enable',
                'rtmap custom_rtmap_to_ospf 10 match matchstr src_proto:local',
                'rtmap custom_rtmap_to_ospf 10 set setstr ospf_rtype:1,metric:51,action:permit',
                'rtmap custom_rtmap_to_ospf 20 comment ""',
                'rtmap custom_rtmap_to_ospf 20 enable',
                'rtmap custom_rtmap_to_ospf 20 match matchstr src_proto:subshare',
                'rtmap custom_rtmap_to_ospf 20 set setstr ospf_rtype:1,metric:52,action:permit',
                'rtmap custom_rtmap_to_ospf 30 comment ""',
                'rtmap custom_rtmap_to_ospf 30 enable',
                'rtmap custom_rtmap_to_ospf 30 match matchstr src_proto:bgp',
                'rtmap custom_rtmap_to_ospf 30 set setstr ospf_rtype:1,metric:53,action:deny',
                'ospf redistribute route-map custom_rtmap_to_ospf outbound'
            ]
            self.sp1.config_SP_OSPF(self.custom_rtmap_to_ospf)
        else:
            self.bgp_ospf_redistribution = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
            self.sp1.config_SP_OSPF(self.bgp_ospf_redistribution)

        self.step.genStep("In SP2 change ospf metric subnet share to 10. ")
        self.ChangeSP2_ospf_subnetshare_metric('10')
        time.sleep(5)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS metric number. ")
        ebgpmetric = self.getSP1_ebgp_metric()
        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
        self.step.genInfo(json.dumps(lst1, indent=4))

        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, change ebgp AD number to 20.")
        self.ospfc = ['system admin-distance ebgp 20']
        self.sp1.config_SP_OSPF(self.ospfc)
        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.config_SP_OSPF(self.ospfc1)
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
            self.sp1.config_SP_OSPF(self.ospfc1)
        time.sleep(5)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))
        self.step.genStep(
            " SP1 will not advertise ebgp to SP2, because ebgp AD is 20, LRN_SPS AD is 20. EBGP metric is 20, LRN_SPS metric is 10.")
        if adinfo["OSPF-REM"] == adinfo["EBGP"]:
            self.step.genInfo(" EBGP metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out ebgp to remote SP or it may not send out ebgp to remote SP.")
                raise AssertionError(" ebgp ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct.")
                self.SP2_hasNORoute_from_SP1()
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct.")
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the ebgp as the best and will advertise to remote side.")
                self.SP2_hasRoute_from_SP1()
        elif adinfo["OSPF-REM"] < adinfo["EBGP"]:
            self.step.genInfo(" SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
            self.SP2_hasNORoute_from_SP1()
        elif adinfo["OSPF-REM"] > adinfo["EBGP"]:
            self.step.genInfo(" SP1 picks the ebgp as the best and will advertise to remote side.")
            self.SP2_hasRoute_from_SP1()

    def getSP1_ebgp_metric(self):
        count = 0
        while count < 12:
            time.sleep(10)
            lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
            self.step.genInfo(json.dumps(lst1, indent=4))
            for x in lst1:
                m0 = re.search(r'%s' % self.tgb3Eth2_with_zero, x)
                if m0 != None:
                    m1 = re.search(r'LRN_BGP/EBGP', x)
                    if m1 != None:
                        self.step.genInfo(" In SP1 found %s source EBGP. " % self.tgb3Eth2_with_zero)
                        m2 = re.search(r'metric\s(\d+)\s', x)
                        if m2 != None:
                            self.step.genInfo(" SP1 %s EBGP metric: %s" % (self.tgb3Eth2_with_zero, m2.group(1)))
                            ebgpmetric = m2.group(1)
                            logger.info(ebgpmetric)
                            return ebgpmetric
                            count = 100
                            break
            count = count + 1

        if count != 101:
            self.step.genInfo(" Can not find ebgp %s in SP1 . " % self.tgb3Eth2_with_zero)
            raise AssertionError("  Can not find ebgp %s in SP1 . " % self.tgb3Eth2_with_zero)

    def SP1_multiSameRoute_EBGP_changeEBGPAD_to19(self):
        self.step.genStep("In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share.")
        if self.beyond_821x:
            ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.config_SP_OSPF(ospfc1)
            self.sp2.config_SP_OSPF(ospfc1)
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
            self.sp1.config_SP_OSPF(ospfc1)
            self.sp2.config_SP_OSPF(ospfc1)

        self.step.genStep("In SP2 change ospf metric subnet share to 10.")
        self.ChangeSP2_ospf_subnetshare_metric('10')
        time.sleep(5)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS metric number. ")
        ebgpmetric = self.getSP1_ebgp_metric()
        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
        self.step.genInfo(json.dumps(lst1, indent=4))

        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, change ebgp AD number to 19.")
        self.ospfc = ['system admin-distance ebgp 19']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))
        self.step.genStep(" SP1 will advertise ebgp to SP2, because ebgp AD is 19, LRN_SPS AD is 20.")
        if adinfo["OSPF-REM"] == adinfo["EBGP"]:
            self.step.genInfo(" EBGP metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out ebgp to remote SP or it may not send out ebgp to remote SP.")
                raise AssertionError(" ebgp ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
                self.SP2_hasNORoute_from_SP1()
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the ebgp as the best and will advertise to remote side.")
                self.SP2_hasRoute_from_SP1()
        elif adinfo["OSPF-REM"] < adinfo["EBGP"]:
            self.step.genInfo(" SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
            self.SP2_hasNORoute_from_SP1()
        elif adinfo["OSPF-REM"] > adinfo["EBGP"]:
            self.step.genInfo(" SP1 picks the ebgp as the best and will advertise to remote side. This is correct.")
            self.SP2_hasRoute_from_SP1()
            self.step.genInfo(" SP1 picks the ebgp as the best and will advertise to remote side. This is correct.")

    def SP1_multiSameRoute_EBGP_changeSubnetshareMetric_to21_changeEBGPAD_to20(self):
        self.step.genStep(
            " In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share. In SP2 change ospf metric subnet share to 10. ")

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)
        self.sp2.config_SP_OSPF(self.ospfc1)
        time.sleep(3)

        self.ChangeSP2_ospf_subnetshare_metric('21')
        time.sleep(5)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS metric number. ")
        ebgpmetric = self.getSP1_ebgp_metric()
        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
        self.step.genInfo(json.dumps(lst1, indent=4))

        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, change ebgp AD number to 20.")
        self.ospfc = ['system admin-distance ebgp 20']
        self.sp1.config_SP_OSPF(self.ospfc)

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)
        self.sp2.config_SP_OSPF(self.ospfc1)
        time.sleep(5)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))
        self.step.genStep(
            " SP1 will advertise ebgp to SP2, because ebgp AD is 20, LRN_SPS AD is 20. EBGP metric is 20, LRN_SPS metric is 21.")
        if adinfo["OSPF-REM"] == adinfo["EBGP"]:
            self.step.genInfo(" EBGP metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out ebgp to remote SP or it may not send out ebgp to remote SP.")
                raise AssertionError(" ebgp ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
                self.SP2_hasNORoute_from_SP1()
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the ebgp as the best and will advertise to remote side. This is correct.")
                self.SP2_hasRoute_from_SP1()
                self.step.genInfo(" SP1 picks the ebgp as the best and will advertise to remote side. This is correct.")
        elif adinfo["OSPF-REM"] < adinfo["EBGP"]:
            self.step.genInfo(" SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
            self.SP2_hasNORoute_from_SP1()
        elif adinfo["OSPF-REM"] > adinfo["EBGP"]:
            self.step.genInfo(" SP1 picks the ebgp as the best and will advertise to remote side.")
            self.SP2_hasRoute_from_SP1()

    def ChangeSP2_ospf_subnetshare_metric(self, num=50):
        self.step.genStep(" Change SP2 ospf subnetshare metric number. ")
        if self.beyond_821x:
            internal_set_cmd = "internal set modify - /cn/routing/rtmap/config/map/%s/map_type value string %s"
            self.custom_rtmap_to_subsh = [
                internal_set_cmd % ('custom_rtmap_to_subsh', 'subshare-out'),
                'rtmap custom_rtmap_to_subsh 10 comment ""',
                'rtmap custom_rtmap_to_subsh 10 enable',
                'rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local',
                'rtmap custom_rtmap_to_subsh 10 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 20 comment ""',
                'rtmap custom_rtmap_to_subsh 20 enable',
                'rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp',
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 comment ""',
                'rtmap custom_rtmap_to_subsh 30 enable',
                'rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf',
                'rtmap custom_rtmap_to_subsh 30 set setstr metric:%s,action:permit' % num,
                'system auto-subnet route-map custom_rtmap_to_subsh outbound'
            ]
            self.sp2.config_SP_OSPF(self.custom_rtmap_to_subsh)

            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')

            self.custom_rtmap_to_ospf = [
                'no rtmap custom_rtmap_to_ospf',
                internal_set_cmd % ('custom_rtmap_to_ospf', 'ospf-out'),
                'rtmap custom_rtmap_to_ospf 10 comment ""',
                'rtmap custom_rtmap_to_ospf 10 enable',
                'rtmap custom_rtmap_to_ospf 10 match matchstr src_proto:local',
                'rtmap custom_rtmap_to_ospf 10 set setstr ospf_rtype:1,metric:51,action:permit',
                'rtmap custom_rtmap_to_ospf 20 comment ""',
                'rtmap custom_rtmap_to_ospf 20 enable',
                'rtmap custom_rtmap_to_ospf 20 match matchstr src_proto:subshare',
                'rtmap custom_rtmap_to_ospf 20 set setstr ospf_rtype:1,metric:52,action:permit',
                'rtmap custom_rtmap_to_ospf 30 comment ""',
                'rtmap custom_rtmap_to_ospf 30 enable',
                'rtmap custom_rtmap_to_ospf 30 match matchstr src_proto:bgp',
                'rtmap custom_rtmap_to_ospf 30 set setstr ospf_rtype:1,metric:53,action:deny',
                'ospf redistribute route-map custom_rtmap_to_ospf outbound'
            ]
            self.sp2.config_SP_OSPF(self.custom_rtmap_to_ospf)
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'system auto-subnet ospf-redistribute metric %s' % num,
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
            self.sp2.config_SP_OSPF(self.ospfc1)
        self.count = 0
        while self.count < 12:
            time.sleep(5)
            lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
            self.step.genInfo(json.dumps(lst1, indent=4))
            for x in lst1:
                m11 = re.search(r'LRN_SPS', x)
                if m11 != None:
                    self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                    m21 = re.search(r'metric\s(\d+)\s', x)
                    if m21 != None:
                        self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                        lrnspmetric = m21.group(1)
                        if lrnspmetric == num:
                            self.count = 100
                            break
            self.count = self.count + 1

        if self.count != 101:
            self.step.genInfo(" Can not change SP2 ospf subnet share metric to the number for test case. ")
            raise AssertionError(" == Can not change SP2 ospf subnet share metric to the number for test case. ++")

    def SP2_hasRoute_from_SP1(self):
        self.count = 0
        while self.count < 60:
            time.sleep(5)
            self.lst2 = self.sp2.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
            self.step.genInfo(json.dumps(self.lst2, indent=4))
            for x in self.lst2:
                m22 = re.search('%s' % self.tgb3Eth2_with_zero, x)
                if m22 != None:
                    m11 = re.search(r'LRN_SPS', x)
                    if m11 != None:
                        self.step.genInfo(" In SP2 found %s source from SP1. " % self.tgb3Eth2_with_zero)
                        self.count = 100
                        break
            self.count = self.count + 1
        if self.count != 101:
            self.step.genInfo(" SP2 does not learn %s from SP1. " % self.tgb3Eth2_with_zero)
            raise AssertionError(" == SP2 does not learn %s from SP1. " % self.tgb3Eth2_with_zero)

    def SP2_hasNORoute_from_SP1(self):
        self.count = 0
        while self.count < 12:
            time.sleep(5)
            self.lst2 = self.sp2.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
            self.step.genInfo(json.dumps(self.lst2, indent=4))
            for x in self.lst2:
                m22 = re.search('%s' % self.tgb3Eth2_with_zero, x)
                if m22 != None:
                    m11 = re.search(r'LRN_SPS', x)
                    if m11 == None:
                        self.step.genInfo(" In SP2 not find %s source from SP1. " % self.tgb3Eth2_with_zero)
                        self.count = 100
                        break
            self.count = self.count + 1
        if self.count != 101:
            self.step.genInfo(
                " SP2 learn %s from SP1. SP1 should not subnet share this route." % self.tgb3Eth2_with_zero)
            raise AssertionError(
                " == SP2 learn %s from SP1. SP1 should not subnet share this route. " % self.tgb3Eth2_with_zero)

    def SP1_multiSameRoute_static_advertiseto_SP2(self):
        self.Config_SP1_static_route()
        self.step.genStep(" In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share. ")
        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.config_SP_OSPF(self.ospfc1)
            self.sp2.config_SP_OSPF(self.ospfc1)
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
            self.sp1.config_SP_OSPF(self.ospfc1)
            self.sp2.config_SP_OSPF(self.ospfc1)

        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
        # self.step.genInfo(json.dumps(lst1, indent=4))
        for x in lst1:
            m21 = re.search(r'flags\:.*LOCAL', x)
            if m21 != None:
                m22 = re.search(r'metric\s+(\d+)', x)
                ebgpmetric = m22.group(1)
                break

        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, get Local and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))

        self.step.genStep(" SP1 will advertise Local to SP2, because Local AD is 1. ")
        if adinfo["OSPF-REM"] == adinfo["Local"]:
            self.step.genInfo(" Local metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out static to remote SP or it may not send out static to remote SP.")
                raise AssertionError(" static ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side. ")
                self.SP2_hasNORoute_from_SP1()
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the local as the best and will advertise to remote side.")
                self.SP2_hasRoute_from_SP1()
        elif adinfo["OSPF-REM"] < adinfo["Local"]:
            self.step.genInfo(" SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
            self.SP2_hasNORoute_from_SP1()
        elif adinfo["OSPF-REM"] > adinfo["Local"]:
            self.step.genInfo(" SP1 picks the Local as the best and will advertise to remote side. This is correct.")
            self.SP2_hasRoute_from_SP1()
            self.step.genInfo(" SP1 picks the Local as the best and will advertise to remote side. This is correct.")

    def SP1_multiSameRoute_static_changeAD_to30(self):
        self.Config_SP1_static_route()
        self.step.genStep(" In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share. ")
        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.config_SP_OSPF(self.ospfc1)
            self.sp2.config_SP_OSPF(self.ospfc1)
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
            self.sp1.config_SP_OSPF(self.ospfc1)
            self.sp2.config_SP_OSPF(self.ospfc1)

        self.step.genStep(" In SP1, change local AD number to 30.")
        self.ospfc = ['system admin-distance local 30']
        self.sp1.config_SP_OSPF(self.ospfc)

        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
        # self.step.genInfo(json.dumps(lst1, indent=4))
        for x in lst1:
            m21 = re.search(r'flags\:.*LOCAL', x)
            if m21 != None:
                m22 = re.search(r'metric\s(\d+)', x)
                ebgpmetric = m22.group(1)
                break

        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, get Local and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))

        self.step.genStep(" SP1 will not advertise Local to SP2, because Local AD is 30. ")
        if adinfo["OSPF-REM"] == adinfo["Local"]:
            self.step.genInfo(" Local metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out static to remote SP or it may not send out static to remote SP.")
                raise AssertionError(" static ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side. ")
                self.SP2_hasNORoute_from_SP1()
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the local as the best and will advertise to remote side.")
                self.SP2_hasRoute_from_SP1()
        elif adinfo["OSPF-REM"] < adinfo["Local"]:
            self.step.genInfo(
                " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct.")
            self.SP2_hasNORoute_from_SP1()
            self.step.genInfo(
                " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct.")
        elif adinfo["OSPF-REM"] > adinfo["Local"]:
            self.step.genInfo(" SP1 picks the Local as the best and will advertise to remote side. ")
            self.SP2_hasRoute_from_SP1()

    def SP1_multiSameRoute_static_changeAD_to20_metric_to10(self):
        self.Config_SP1_static_route()
        self.step.genStep(" In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share. ")
        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)
        self.sp2.config_SP_OSPF(self.ospfc1)

        self.step.genStep(" In SP1, change local AD number to 20.")
        self.ospfc = ['system admin-distance local 20']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" In SP1, change metric number to 10.")
        self.ospfc = ['subnet %s nexthop %s metric 10' % (self.tgb3Eth2_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
        # self.step.genInfo(json.dumps(lst1, indent=4))
        for x in lst1:
            m21 = re.search(r'flags\:.*LOCAL', x)
            if m21 != None:
                m22 = re.search(r'metric\s(\d+)', x)
                ebgpmetric = m22.group(1)
                break

        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, get Local and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))

        self.step.genStep(" SP1 will advertise Local to SP2, because Local AD metric is 10. ")
        if adinfo["OSPF-REM"] == adinfo["Local"]:
            self.step.genInfo(" Local metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out static to remote SP or it may not send out static to remote SP.")
                raise AssertionError(" static ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
                self.SP2_hasNORoute_from_SP1()
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the local as the best and will advertise to remote side. This is correct.")
                self.SP2_hasRoute_from_SP1()
                self.step.genInfo(
                    " SP1 picks the local as the best and will advertise to remote side. This is correct.")
        elif adinfo["OSPF-REM"] < adinfo["Local"]:
            self.step.genInfo(" SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
            self.SP2_hasNORoute_from_SP1()
        elif adinfo["OSPF-REM"] > adinfo["Local"]:
            self.step.genInfo(" SP1 picks the Local as the best and will advertise to remote side. ")
            self.SP2_hasRoute_from_SP1()

    def cleanup_static_routes_from_SP(self):
        for sp, sp_session in enumerate(self.spsessions):
            self.step.genInfo("Clean Up static routes from SP: %s" % self.sp_name[sp])
            applianceCliToShell(sp_session)
            ret_subnet = sp_session.execute('sc sh run | grep subnet | grep dir', timeout=60)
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

    def tearDown(self):
        # self.sp1.delRoutemap(self.spsessions[0])
        # self.sp2.delRoutemap(self.spsessions[1])
        self.cleanup_Overlay()
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp2_wan0]
        self.sp2.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr4 ip %s label' % self.sp1_wan0]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.ospfc = ['no system router rtr5 ip %s label' % self.sp1_wan1]
        self.sp1.config_SP_OSPF(self.ospfc)

        vrc4 = ['config t', 'no router ospf 1', 'end']
        for x in vrc4:
            self.vrs[0]['vr_sess'].execute(x)

        vrc5 = ['config t', 'no router ospf 1', 'no router bgp 1000', 'no router bgp 100', 'end']
        for x in vrc5:
            self.vrs[2]['vr_sess'].execute(x)

        vrc6 = ['config t', 'no router ospf 1', 'no route-map for95-20', 'no ip prefix-list for95-20', 'end']
        for x in vrc6:
            self.vrs[1]['vr_sess'].execute(x)

        self.ospfc = ['no ospf interface lan2', 'ospf disable']
        self.sp2.config_SP_OSPF(self.ospfc)

        self.cleanup_static_routes_from_SP()

        clearAllVRInfo(self.vrs)
        self.spsessions[0].close()
        self.spsessions[1].close()

    def SP1_multiSameRoute_iBGP_changeSubnetshareMetric_to10(self):
        self.step.genStep(" In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share. ")
        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp2.config_SP_OSPF(self.ospfc1)

        self.ChangeSP2_ospf_subnetshare_metric('10')
        time.sleep(5)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS metric number. ")
        ebgpmetric = self.SP1_has_iBGP_route()

        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
        # self.step.genInfo(json.dumps(lst1, indent=4))
        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)

        self.sp1.configStaticRouteOnSP(self.vra7g5_with_zero, self.vra7_g2, 'disable', 'disable', 'disable', 5, 0)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))

        self.step.genStep(
            " SP1 should not advertise ibgp to SP2, because subnetshare metric is 10 is smaller than ibgp. ")
        if adinfo["OSPF-REM"] == adinfo["IBGP"]:
            self.step.genInfo(" IBGP metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out ibgp to remote SP or it may not send out ibgp to remote SP.")
                raise AssertionError(" ibgp ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct.")
                self.SP2_hasNORoute_from_SP1()
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct.")
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side.")
                self.SP2_hasRoute_from_SP1()
        elif adinfo["OSPF-REM"] < adinfo["IBGP"]:
            self.step.genInfo(" SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
            self.SP2_hasNORoute_from_SP1()
        elif adinfo["OSPF-REM"] > adinfo["IBGP"]:
            self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side.")
            self.SP2_hasRoute_from_SP1()

    def SP1_has_iBGP_route(self):
        count = 0
        while count < 12:
            time.sleep(10)
            lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
            self.step.genInfo(json.dumps(lst1, indent=4))
            for x in lst1:
                m1 = re.search(r'LRN_BGP/IBGP', x)
                if m1 != None:
                    self.step.genInfo(" In SP1 found %s source IBGP. " % self.tgb3Eth2_with_zero)
                    m2 = re.search(r'metric\s(\d+)\s', x)
                    if m2 != None:
                        self.step.genInfo(" SP1 %s IBGP metric: %s" % (self.tgb3Eth2_with_zero, m2.group(1)))
                        ebgpmetric = m2.group(1)
                        return ebgpmetric

            count = count + 1
        if count == 11:
            self.step.genInfo(" SP1 not learn %s from iBGP peer. " % self.tgb3Eth2_with_zero)
            raise AssertionError(" SP1 did not learn %s from iBGP peer. " % self.tgb3Eth2_with_zero)

    def SP1_has_EBGP_route(self):
        count = 0
        while count < 12:
            time.sleep(10)
            lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
            self.step.genInfo(json.dumps(lst1, indent=4))
            for x in lst1:
                m1 = re.search(r'LRN_BGP/EBGP', x)
                if m1 != None:
                    self.step.genInfo(" In SP1 found %s source EBGP. " % self.tgb3Eth2_with_zero)
                    m2 = re.search(r'metric\s(\d+)\s', x)
                    if m2 != None:
                        self.step.genInfo(" SP1 %s EBGP metric: %s" % (self.tgb3Eth2_with_zero, m2.group(1)))
                        ebgpmetric = m2.group(1)
                        return ebgpmetric

            count = count + 1
        if count == 11:
            self.step.genInfo(" SP1 not learn %s from EBGP peer. " % self.tgb3Eth2_with_zero)
            raise AssertionError(" SP1 did not learn %s from EBGP peer. " % self.tgb3Eth2_with_zero)

    def SP1_multiSameRoute_IBGP_changeIBGPAD_to22(self):
        self.step.genStep(
            " In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share. In SP2 change ospf metric subnet share to 10. ")

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)

        # self.ChangeSP2_ospf_subnetshare_metric('10')
        ebgpmetric = self.SP1_has_iBGP_route()

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS metric number. ")
        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)

        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, change ibgp AD number to 22.")
        self.ospfc = ['system admin-distance ibgp 22']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))
        self.step.genStep(" SP1 will not advertise ibgp to SP2, because ibgp AD is 22, LRN_SPS AD is 20. ")
        if adinfo["OSPF-REM"] == adinfo["EBGP"]:
            self.step.genInfo(" IBGP metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out ibgp to remote SP or it may not send out ibgp to remote SP.")
                raise AssertionError(" ibgp ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
                self.SP2_hasNORoute_from_SP1()
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side.")
                self.SP2_hasRoute_from_SP1()
        elif adinfo["OSPF-REM"] < adinfo["IBGP"]:
            self.step.genInfo(
                " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct.")
            self.SP2_hasNORoute_from_SP1()
            self.step.genInfo(
                " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct.")
        elif adinfo["OSPF-REM"] > adinfo["IBGP"]:
            self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side.")
            self.SP2_hasRoute_from_SP1()

    def SP1_multiSameRoute_IBGP_changeIBGPAD_to19(self):
        self.step.genStep(" In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share. ")

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)

        # self.ChangeSP2_ospf_subnetshare_metric('10')
        ebgpmetric = self.SP1_has_iBGP_route()

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS metric number. ")
        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)

        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, change ibgp AD number to 19.")
        self.ospfc = ['system admin-distance ibgp 19']
        self.sp1.config_SP_OSPF(self.ospfc)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))
        self.step.genStep(" SP1 will advertise ibgp to SP2, because ibgp AD is 19, LRN_SPS AD is 20. ")
        if adinfo["OSPF-REM"] == adinfo["EBGP"]:
            self.step.genInfo(" IBGP metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out ibgp to remote SP or it may not send out ibgp to remote SP.")
                raise AssertionError(" ibgp ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
                self.SP2_hasNORoute_from_SP1()
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side.")
                self.SP2_hasRoute_from_SP1()
        elif adinfo["OSPF-REM"] < adinfo["IBGP"]:
            self.step.genInfo(" SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
            self.SP2_hasNORoute_from_SP1()
        elif adinfo["OSPF-REM"] > adinfo["IBGP"]:
            self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side. This is correct.")
            self.SP2_hasRoute_from_SP1()
            self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side. This is correct.")

    def SP1_multiSameRoute_IBGP_changeSubnetshareMetric21(self):
        self.step.genStep(
            " In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share. Change SP2 subnet share metric 21. ")

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)

        self.ChangeSP2_ospf_subnetshare_metric('21')
        time.sleep(5)
        ebgpmetric = self.SP1_has_iBGP_route()

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS metric number. ")
        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)

        for x in lst1:
            m11 = re.search(r'LRN_SPS', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

                    # self.step.genStep(" In SP1, change ibgp AD number to 19.")
        # self.ospfc=['system admin-distance ibgp 19' ]
        # self.sp1.config_SP_OSPF(self.ospfc)

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)

        self.step.genStep(" In SP1, get LRN_BGP and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))
        self.step.genStep(" SP1 will advertise ibgp to SP2, because ibgp metric 20, LRN_SPS metric 21. ")
        if adinfo["OSPF-REM"] == adinfo["IBGP"]:
            self.step.genInfo(" IBGP metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out ibgp to remote SP or it may not send out ibgp to remote SP.")
                raise AssertionError(" ibgp ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
                self.SP2_hasNORoute_from_SP1()
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side. This is correct.")
                self.SP2_hasRoute_from_SP1()
                self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side. This is correct.")
        elif adinfo["OSPF-REM"] < adinfo["IBGP"]:
            self.step.genInfo(" SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
            self.SP2_hasNORoute_from_SP1()
        elif adinfo["OSPF-REM"] > adinfo["IBGP"]:
            self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side.")
            self.SP2_hasRoute_from_SP1()

    def Config_OSPF_SP1_VR8(self):
        self.step.genStep(" Config SP1 lan2 ospf with VR8. ")
        ospfcli = ["config t", "router ospf 1", "router-id %s" % self.vra8routerid,
                   (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra8g5_zero,
                   (("network %s 0.0.0.255 area 0.0.0.0")) % self.vra8g2_zero, "exit", "exit"]
        for x in ospfcli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        if not self.beyond_821x:
            self.ospfc = [
                'bgp disable',
                'ospf disable',
                'ospf router-id %s' % self.sprouterid,
                'ospf enable',
                'no ospf redistribute bgp',
                'no ospf redistribute local',
                'no ospf redistribute subnet-shared',
                (('ospf interface lan2 area 0.0.0.0'))
            ]
        else:
            self.ospfc = [
                "bgp disable",
                "ospf disable",
                "ospf router-id %s" % self.sprouterid,
                'ospf enable',
                (("ospf interface lan2 area 0.0.0.0")),
                "rtmap custom_rtmap_to_ospf 10 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 20 set setstr action:deny",
                "rtmap custom_rtmap_to_ospf 30 set setstr action:deny"
            ]
        self.sp1.config_SP_OSPF(self.ospfc)

        if not self.beyond_821x:
            self.ospfc = ['system auto-subnet ospf-redistribute enable']
        else:
            internal_set_cmd = "internal set modify - /cn/routing/rtmap/config/map/%s/map_type value string %s"
            self.ospfc = [
                internal_set_cmd % ('custom_rtmap_to_subsh', 'subshare-out'),
                'rtmap custom_rtmap_to_subsh 10 comment ""',
                'rtmap custom_rtmap_to_subsh 10 enable',
                'rtmap custom_rtmap_to_subsh 10 match matchstr src_proto:local',
                'rtmap custom_rtmap_to_subsh 10 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 20 comment ""',
                'rtmap custom_rtmap_to_subsh 20 enable',
                'rtmap custom_rtmap_to_subsh 20 match matchstr src_proto:bgp',
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 comment ""',
                'rtmap custom_rtmap_to_subsh 30 enable',
                'rtmap custom_rtmap_to_subsh 30 match matchstr src_proto:ospf',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'system auto-subnet route-map custom_rtmap_to_subsh outbound'
            ]
        self.sp1.config_SP_OSPF(self.ospfc)
        self.step.genStep("Verify SP1, VR8 ospf is established ")
        self.isup = self.sp1.ChkOSPFNeighbor_State_Loop(self.vra8routerid)
        # self.isup=self.sp1.ChkOSPFNeighbor_State_Loop(self.vra8_g2)
        if self.isup == 'yes':
            self.step.genStep("OSPF neighbor %s, State is Up and Admin is Up" % self.vra8routerid)
        else:
            self.step.genStep("OSPF neighbor %s, State is NOT up" % self.vra8routerid)
            assert_equal(self.isup, 'yes')

    def Delete_OSPF_SP1_VR8(self):
        self.step.genStep(" Delete SP1 lan2 ospf with VR8. ")
        ospfcli = [
            "config t",
            "router ospf 1",
            (("no network %s 0.0.0.255 area 0.0.0.0")) % self.vra8g2_zero,
            "exit",
            "exit"
        ]
        for x in ospfcli:
            self.vrs[0]['vr_sess'].execute(x, timeout=180)

        self.ospfc = ["ospf disable"]
        self.sp1.config_SP_OSPF(self.ospfc)

    def SP1_multiSameRoute_OSPF_changeAD_to10(self):

        self.step.genStep(" In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share.  ")

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)
        self.sp2.config_SP_OSPF(self.ospfc1)

        # self.ChangeSP2_ospf_subnetshare_metric('21')
        ebgpmetric = self.SP1_has_OSPF_route()

        self.step.genStep(" In SP1, change ospf AD number to 10.")
        self.ospfc = ['system admin-distance ospf 10']
        self.sp1.config_SP_OSPF(self.ospfc)
        time.sleep(10)

        self.step.genStep(" In SP1, get LRN_OSPF and LRN_SPS metric number. ")
        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)

        for x in lst1:
            m11 = re.search(r'flags\:.*LRN_SPS.*LRN_OSPF', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, get LRN_OSPF and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))
        self.step.genStep(" SP1 will advertise ospf to SP2, because ospf AD 10. ")
        if adinfo["OSPF-REM"] == adinfo["OSPF"]:
            self.step.genInfo(" OSPF metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out ospf to remote SP or it may not send out ospf to remote SP.")
                raise AssertionError(" ospf ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
                self.SP2_hasNORoute_from_SP1()
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side. ")
                self.SP2_hasRoute_from_SP1()
        elif adinfo["OSPF-REM"] < adinfo["OSPF"]:
            self.step.genInfo(" SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
            self.SP2_hasNORoute_from_SP1()
        elif adinfo["OSPF-REM"] > adinfo["OSPF"]:
            self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side. This is correct.")
            self.SP2_hasRoute_from_SP1()
            self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side. This is correct.")

    def SP1_multiSameRoute_OSPF_changeSubnetshareMetric_to19(self):
        self.step.genStep(" In SP1 enable bgp, ospf subnet share. In SP2 enable bgp, ospf subnet share.  ")
        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:permit',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ospf', set_action='deny')
            self.sp2.configBGPOutboundRouteMapOnSP(set_sp=1, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute enable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp2.config_SP_OSPF(self.ospfc1)

        self.ChangeSP2_ospf_subnetshare_metric('19')
        time.sleep(5)
        ebgpmetric = self.SP1_has_OSPF_route()
        time.sleep(5)

        if self.beyond_821x:
            self.ospfc1 = [
                'rtmap custom_rtmap_to_subsh 20 set setstr action:deny',
                'rtmap custom_rtmap_to_subsh 30 set setstr action:permit',
                'rtmap custom_rtmap_to_ospf 30 set setstr action:deny'
            ]
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ospf', set_action='deny')
            self.sp1.configBGPOutboundRouteMapOnSP(set_sp=0, src_proto='ss-ospf', set_action='deny')
        else:
            self.ospfc1 = [
                'system auto-subnet bgp-redistribute disable',
                'system auto-subnet ospf-redistribute enable',
                'no ospf redistribute bgp',
                'no bgp redistribute ospf'
            ]
        self.sp1.config_SP_OSPF(self.ospfc1)

        self.step.genStep(" In SP1, get LRN_OSPF and LRN_SPS metric number. ")
        lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)

        for x in lst1:
            m11 = re.search(r'flags\:.*LRN_SPS.*LRN_OSPF', x)
            if m11 != None:
                self.step.genInfo(" In SP1 found %s source from SP2. " % self.tgb3Eth2_with_zero)
                m21 = re.search(r'metric\s(\d+)\s', x)
                if m21 != None:
                    self.step.genInfo(" SP1 %s LRN_SPS metric: %s" % (self.tgb3Eth2_with_zero, m21.group(1)))
                    lrnspmetric = m21.group(1)
                    break

        self.step.genStep(" In SP1, get LRN_OSPF and LRN_SPS admin distance number. ")
        adinfo = self.sp1.new_Admin_Distance_Info()
        self.step.genInfo(json.dumps(adinfo, indent=4))
        self.step.genStep(" SP1 will not advertise ospf to SP2, because ospf metric is 20, subnetshare is 19. ")
        if adinfo["OSPF-REM"] == adinfo["OSPF"]:
            self.step.genInfo(" OSPF metric: %s, LRN_SPS metric: %s " % (ebgpmetric, lrnspmetric))
            if ebgpmetric == lrnspmetric:
                self.step.genInfo(
                    " SP1 random pick the best. It may send out ospf to remote SP or it may not send out ospf to remote SP.")
                raise AssertionError(" ospf ad is equal to subnetshare ad, metric are the same. ")
            elif ebgpmetric > lrnspmetric:
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct. ")
                self.SP2_hasNORoute_from_SP1()
                self.step.genInfo(
                    " SP1 picks the remote learns as the best and will NOT advertise back to remote side. This is correct. ")
            elif ebgpmetric < lrnspmetric:
                self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side. ")
                self.SP2_hasRoute_from_SP1()
        elif adinfo["OSPF-REM"] < adinfo["OSPF"]:
            self.step.genInfo(" SP1 picks the remote learns as the best and will NOT advertise back to remote side.")
            self.SP2_hasNORoute_from_SP1()
        elif adinfo["OSPF-REM"] > adinfo["OSPF"]:
            self.step.genInfo(" SP1 picks the ibgp as the best and will advertise to remote side.")
            self.SP2_hasRoute_from_SP1()

    def SP1_has_OSPF_route(self):
        count = 0
        while count < 18:
            time.sleep(10)
            lst1 = self.sp1.Show_Subnet_Dump_list(self.tgb3Eth2_with_zero)
            self.step.genInfo(json.dumps(lst1, indent=4))
            for x in lst1:
                self.step.genInfo(" ===================================  ")
                self.step.genInfo(x)
                self.step.genInfo(" ===================================  ")
                m1 = re.search(r'%s' % self.tgb3Eth2_with_zero, x)
                if m1 != None:
                    m3 = re.search(r'flags:.*LRN_OSPF,%s' % self.vra8_g2, x)
                    if m3 != None:
                        self.step.genInfo(" In SP1 found %s source OSPF. " % self.tgb3Eth2_with_zero)
                        m2 = re.search(r'metric\s(\d+)\s', x)
                        if m2 != None:
                            self.step.genInfo(" SP1 %s OSPF metric: %s" % (self.tgb3Eth2_with_zero, m2.group(1)))
                            ebgpmetric = m2.group(1)
                            return ebgpmetric

            count = count + 1
        if count == 17:
            self.step.genInfo(" SP1 not learn %s from OSPF peer. " % self.tgb3Eth2_with_zero)
            raise AssertionError(" SP1 did not learn %s from OSPF peer. " % self.tgb3Eth2_with_zero)

    def Config_SP1_static_route(self):
        self.sp1.configStaticRouteOnSP(self.tgb3Eth2_with_zero, self.vra2_g2, 'enable', 'disable', 'disable', 8, 0)

    def Delete_SP1_static_route(self):
        self.ospfc = ['no subnet %s nexthop %s' % (self.tgb3Eth2_with_zero, self.vra2_g2)]
        self.sp1.config_SP_OSPF(self.ospfc)

