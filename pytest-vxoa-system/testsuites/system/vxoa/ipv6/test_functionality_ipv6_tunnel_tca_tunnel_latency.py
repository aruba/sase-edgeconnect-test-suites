import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ipv6,
    pytest.mark.functionality_ipv6_tunnel_common,
    pytest.mark.TestFunctionalityIPV6TunnelTCATunnelLatency,
    pytest.mark.skip()
]
class TestFunctionalityIPV6TunnelOptIPTCATunnelLatency(SystemVxoaIPV6Temp, FlowsHelpers, TestCase):
    """
    VXOA-30633: Functionaltiy of Threshold Crossing Alerts: IPv6 Tunnel Latency
    author: ytan
    """
    def init_sps(self):
        self.spa = 'a'
        self.spb = 'b'

    def init(self):
        self.wanIPs = [[self.tb_para["SP1_APPIPV6"].lower(), self.tb_para["SP2_APPIPV6"].lower()]]
        self.tgdpIPs = [[self.tb_para["TG1_DPIPV6"].lower(), self.tb_para["TG2_DPIPV6"].lower()]]
        self.is_ipv4_traffic = False
        self.is_ipv6_traffic = False
        self.config_cmds = self.drive_data['tunnel_latency']
        self.wanemsessions = [createWanemCliSession(0)]

        # self.loss[0] is for wanem0, self.loss[1] is for wanem1,
        # self.loss[0][0] is for wanem0 eth1, self.loss[0][1] is for wanem0 eth2,
        # self.loss[1][0] is for wanem1 eth1, self.loss[1][1] is for wanem1 eth2,
        self.loss = [["1000 1000 2000 30", "1000 1000 2000 0"],
                     ["", ""]
                     ]

    def before(self):
        self.step.genInfo("Disable all alarms")
        for cmd in ["utilization", "latency", "wan-side-tx-throughput", "lan-side-rx-throughput"]:
            self.spsessions[0].execute("tca %s default disable" % cmd)
            self.spsessions[0].execute('no tca %s default rising' % cmd)

        output = self.spsessions[0].execute("show alarms")
        ids = re.findall(r"Sequence Id:(.*)", output)
        for id in ids:
            self.spsessions[0].execute("alarms acknowledge %d" % int(id))
            self.spsessions[0].execute("alarms clear %d" % int(id))


    def __configWanem(self):
        for i, wanemsess in enumerate(self.wanemsessions):
            # self.loss[i][0]:
            # eth1: 35000 35000 0 5
            # self.loss[i][1]:
            # eth2: 35000 35000 0 5
            self.__cfgWanDelayLoss(wanemsess, self.loss[i][0], self.loss[i][1])

    def __cfgWanDelayLoss(self, wanemsession, eth1_cfg, eth2_cfg):
        """
        wanemsession: cli session to wanem
        eth1_cfg, eth2_cfg: "'In Rate' 'Out Rate' 'Delay' 'Loss'", e.g. "20000 20000 0 0"
        """

        version = wanemsession.execute("cat /etc/redhat-release|awk '{print $3}'")
        # old: labtools:/export/home/sqa/tools
        # new: sponges1:/sqa/tools
        config_string = ""

        if eth1_cfg == "" and eth2_cfg == "":
            wanemsession.execute('rmmod kwanem')
            return

        if eth1_cfg == "" and eth2_cfg != "":
            logging.info("Need to config eth2: %s" % eth2_cfg)
            config_string = 'echo -ne "eth2 %s\n" > config' % eth2_cfg

        if eth1_cfg != "":
            logging.info("Need to config eth1: %s" % eth1_cfg)
            config_string = 'echo -ne "eth1 %s' % eth1_cfg

        if eth1_cfg != "" and eth2_cfg == "":
            config_string += '\n" > config'

        if eth2_cfg != "" and eth1_cfg != "":
            logging.info("Need to config eth2: %s" % eth2_cfg)
            config_string += '\neth2 %s\n" > config' % eth2_cfg

        cmds = ['mkdir /tools',
                'mount -o vers=3 sponges1:/sqa/tools/x86_64/linux/redhat/fedora%s/tools /tools' % version,
                'cp /tools/lib/kwanem.FC%s.ko /root' % version, 'cd /root', 'insmod kwanem.FC%s.ko' % version,
                config_string, 'cat config > /proc/kwanem/config',
                'umount /tools', 'rm -rf /tools config kwanem.FC%s.ko' % version,
                'cat /proc/kwanem/config_adapters']
        for cmd in cmds:
            logging.info('Execute cmd: %s' % cmd)
            ret = wanemsession.execute(cmd)
            logging.info('Response: %s' % ret)

    def after(self):
        self.step.genStep('On appliance A, config TCA: %s.')
        self.step.genInfo(self.spsessions[0].execute('tca %s default %s raise-threshold %s clear-threshold %s sample-count %s' % (
            self.config_cmds[0], self.config_cmds[1], self.config_cmds[2], self.config_cmds[3], self.config_cmds[4])))
        self.step.genInfo(self.spsessions[0].execute('tca %s default enable' % self.config_cmds[0]))
        self.step.genInfo(self.spsessions[0].execute('write memory'))

        self.tca_alarm = "The second-sampled average latency exceeds the threshold of %sms for the last minute-sample" % self.config_cmds[2]

        self.searchAlarm('clear')

        self.step.genStep('Configure latency on wanem1')
        self.__configWanem()
        self.pingingFlood()

        self.step.genStep('Verify alarm "%s" is triggered.' % self.tca_alarm)
        assert_true(self.searchAlarm('raise', loops=100))

        self.step.genStep('Remove kwanem module.')
        for wanemsess in self.wanemsessions:
            wanemsess.execute('rmmod kwanem')

        self.tgs[0]['tgsess'].execute('killall ping')
        self.pinging()

        self.step.genStep('Verify TCA alarm is cleared.')
        assert_true(self.searchAlarm('clear', loops=100))

    def pingingFlood(self):
        self.tgs[0]['tgsess'].execute('nohup ping %s  -f -s 1400 &' % self.tgs[1]['datapath_ip'])

    def tearDown_Case(self):
        self.tgs[0]['tgsess'].execute('killall ping')
        for wanemsess in self.wanemsessions:
            wanemsess.execute('rmmod kwanem')

    def test_FunctionalityIPV6TunnelOptIPTCATunnelLatency(self):
        self.systemVxoaIPV6Temp()



