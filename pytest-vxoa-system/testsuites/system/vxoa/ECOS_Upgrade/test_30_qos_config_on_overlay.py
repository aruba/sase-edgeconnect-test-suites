import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test30_qos_config_on_overlay
]
class Test30qosconfigonoverlay(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: qos config on overlay Testing.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test30_qos_config_on_overlay(self):
        """
        qos config on verlay
        """
        self.sps_name = ['ecva1', 'ecva2']
        # self.tgs_name = ['TGE1']
        self.init()
        self.sendallTraffic(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'], src='TGA1',
                            dst='TGE1')
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'LAN DSCP Configured',
             'value': 'af11'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'WAN DSCP Configured',
             'value': 'af12'
             }
        ]

        # verfiy flow details
        logger.info(expected_flow_details)
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGA1-ETH1'], dst_ip=self.tb_params['TGE1-ETH1'], port="0",
                                  sp=self.sps[0],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)
        ##############################
        self.sendallTraffic(src_ip=self.tb_params['TGA2-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'], src='TGA2',
                            dst='TGC1')
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'LAN DSCP Configured',
             'value': '62'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'WAN DSCP Configured',
             'value': 'af21'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'LAN TX DSCP',
             'value': '62 (ecn:0)'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'WAN TX DSCP',
             'value': 'af21 (ecn:0)'
             },
            {'section': 'General',
             'sub_section': 'QoS',
             'flow_field': 'WAN RX DSCP',
             'value': 'af21 (ecn:0)'
             }
        ]

        # verfiy flow details
        logger.info(expected_flow_details)
        assert_true(
            self.verifyFlowDetail(src_ip=self.tb_params['TGA2-ETH1'], dst_ip=self.tb_params['TGC1-ETH1'], port="0",
                                  sp=self.sps[1],
                                  multiple_details=True,
                                  expected_flow_details=expected_flow_details))
        self.validate_ping_traffic()
        self.abortTraffic(only_source=True)

    def tearDown(self):
       pass