import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


BASE_VERSION = os.environ['BASE_VXOA_BRANCH']


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.test52_ICSA_DoSManagement_and_TCPHalfOpenSupport,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_3_4_0,
    pytest.mark.skipif(BASE_VERSION < (lab_credentials.get('ip_0425') + "_96694"), reason='Test disabled for this version')
]
class test52_ICSA_DoSManagement_and_TCPHalfOpenSupport(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: vasundhara
    Features: ICSA_DoSManagement_and_TCPHalfOpenSupport
    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version = os.environ['VXOA_BRANCH']
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(
            sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.vrs_name = []
        self.sps_name = []
        self.tgs_name = []

    def test52_ICSA_DoSManagement_and_TCPHalfOpenSupport(self):
        self.sps_name = ['ecve1']
        self.tgs_name = ['TGE1','TGB3','TGD2']
        self.init()
        nepk = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])

        self.step.genStep("ACTION LOG")
        self.step.genStep('Verify in ecve1 appliance spsshell : /var/log/firewall | grep -i embryonic.')
        # self.tgs[0]['tgsess'].execute('hping3 -S <redacted-ip> -p 80 --flood')
        self.tgs[0]['tgsess'].execute(('nohup hping3 -S ' + lab_credentials.get('ip_1906') + ' -p 80 -i u800 &'))
        self.allspsessions[0].execute("_spsshell")
        output = self.allspsessions[0].execute("cat /var/log/firewall | grep -i embryonic")
        assert_true("Metric:Embryonic flows" or "Metric:embryonic-flows" in output)
        assert_true("Event:DoS threshold Max Action raised" in output)
        self.tgs[0]['tgsess'].execute('killall hping3')

        self.step.genStep(('hping3 -R ' + lab_credentials.get('ip_2007') + ' -p 80 --flood in tgd2(non-syn pkts) (No flows must be seen since non-syn and Strick 3-way boxes are checked by default'))
        # output = self.tgs[2]['tgsess'].execute('hping3 -S <redacted-ip> -p 80 --flood &')
        self.tgs[2]['tgsess'].execute(
            ('hping3 -S ' + lab_credentials.get('ip_0854') + ' -p 80 --flood > /tmp/hping.log 2>&1 &')
        )
        output = self.tgs[2]['tgsess'].execute('cat /tmp/hping.log')
        assert_true("flood mode, no replies will be shown" in output)
        self.tgs[2]['tgsess'].execute('killall hping3')

        self.step.genStep("ACTION BLOCK SOURCE")
        self.step.genStep(("Verify ping to " + lab_credentials.get('ip_2005') + " must drop in tgb3"))
        self.tgs[1]['tgsess'].execute(('nohup hping3 -S ' + lab_credentials.get('ip_2005') + ' -p 80 --flood &'))
        res = self.tgs[1]['tgsess'].execute(('ping ' + lab_credentials.get('ip_2005')))
        self.step.genStep(res)

        self.step.genStep("ACTION Drop excess")
        self.step.genStep(("Uncheck non-syn and Strick 3-way boxes and run hping3 -R " + lab_credentials.get('ip_2007') + " -p 80 --flood in tgd2"))
        self.tgs[2]['tgsess'].execute(('nohup hping3 -R ' + lab_credentials.get('ip_2007') + ' -p 80 --flood &'))

        self.tgs[0]['tgsess'].execute('killall hping3')
        self.tgs[1]['tgsess'].execute('killall hping3')
        self.tgs[2]['tgsess'].execute('killall hping3')

    def tearDown(self):
        pass
