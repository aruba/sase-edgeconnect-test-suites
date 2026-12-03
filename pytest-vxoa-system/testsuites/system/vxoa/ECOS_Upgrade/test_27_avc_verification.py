import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test27_avc_verification
]
class Test27avcverification(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: AVC Testing.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test27_avc_verification(self):
        """
        Create sftp,snmp flow and verify the AVC data on flows.
        """
        self.sps_name = ['ecve1']
        self.tgs_name = ['TGE1']
        self.init()
        self.step.genInfo("avc verfiy sftp as ssh appliaction in flow page")
        try:
            self.tgs[0]['tgsess'].execute("sftp %s" % self.tb_params['TGB3-ETH1'])
            time.sleep(10)
            expected_flow_details = [
                {'section': 'AVC/DNS',
                 'sub_section': 'Application',
                 'flow_field': 'Application',
                 'value': 'Ssh (port-protocol)'
                 }
            ]

            # verfiy flow details
            logger.info(expected_flow_details)
            assert_true(
                self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=self.tb_params['TGB3-ETH1'], port="22",
                                      sp=self.sps[0],
                                      multiple_details=True,
                                      expected_flow_details=expected_flow_details))
        except Exception:
            raise
        finally:
            self.tgs[0]['tgsess'].execute('killall sftp')
        time.sleep(30)
        try:
            self.step.genInfo("avc verfiy DNS by sending curl cmd")
            self.tgs[0]['tgsess'].execute("curl www.google.com")
            time.sleep(30)
            expected_flow_details = [
                {'section': 'AVC/DNS',
                 'sub_section': 'Application',
                 'flow_field': 'Application',
                 'value': 'Dns (dpi)'
                 }
            ]

            # verfiy flow details
            logger.info(expected_flow_details)
            assert_true(
                self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=(lab_credentials.get('ip_0385')), port="53",
                                      sp=self.sps[0],
                                      multiple_details=True,
                                      expected_flow_details=expected_flow_details))
        except Exception:
            raise
        finally:
            self.tgs[0]['tgsess'].execute('killall curl')
        time.sleep(30)

        self.step.genInfo("avc verfiy SNMP by sending snmp trap")
        self.tgs[0]['tgsess'].execute(
            ("snmptrap -v 2c -c public " + lab_credentials.get('ip_1995') + " '' SNMPv2-MIB::coldStart SNMPv2-MIB::sysName.0 s 'MyDevice'"))
        time.sleep(30)
        expected_flow_details = [
            {'section': 'AVC/DNS',
             'sub_section': 'Application',
             'flow_field': 'Application',
             'value': 'Snmp (port-protocol)'
             }
        ]

        # verfiy flow details
        logger.info(expected_flow_details)
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGE1-ETH1'], dst_ip=self.tb_params['TGB2-ETH1'], port="162",
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))

    def tearDown(self):
       pass