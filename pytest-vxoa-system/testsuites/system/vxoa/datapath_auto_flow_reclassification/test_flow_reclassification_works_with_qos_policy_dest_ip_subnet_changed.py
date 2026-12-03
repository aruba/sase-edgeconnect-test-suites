import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_flowreclassify,
    pytest.mark.auto_flow_reclassification,
    pytest.mark.test_flow_reclassification_works_with_qos_policy_dest_ip_subnet_changed
]
class TestFlowReclassificationWorksWithQosPolicyDestIPSubnetChanged(SystemVxoaAutoFlowReClassificationTemp,TestCase):
    """
    VXOA-28057: Change Destination IP/Subnet, verify flow gets re-classified.
    author: yye
    """

    # 'init' method to initialize variable
    def init(self):
        self.priority1 = self.drive_data['priority'][0]
        self.priority2= self.drive_data['priority'][3]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tga_eth1_ip = self.tb_para['TG1_DPIP']
        self.tgb_eth1_ip = self.tb_para['TG2_DPIP']
        self.tgb_eth2_ip = self.tb_para['TG4_DPIP']
        self.source_ip_subnet1 = self.generateIpSubnet(self.tga_eth1_ip)
        self.dst_ip_subnet1 = self.generateIpSubnet(self.tgb_eth1_ip)
        self.dst_ip_subnet2 = self.generateIpSubnet(self.tgb_eth2_ip)
        #policy,Route,Opt,QoS
        self.policy=self.drive_data['policy'][2]
        self.protocol = self.drive_data['protocol'][2]

    def generateIpSubnet(self,eth1_ip):
        return '.'.join(re.split(r'\.',eth1_ip)[0:3]) + ".0/24"

    def configQoSPolicy(self):
        self.step.genStep('Add a Qos policy priority with priority : %s,use tga.eth1 ip %s as Source IP/Subnet,tgb.eth1 ip %s as Destination IP/Subnet.' % (self.priority1,self.source_ip_subnet1,self.dst_ip_subnet1))
        self.spsessions[0].execute("no qos-map map1 %s" % self.priority1)
        self.spsessions[0].execute('qos-map map1 %s match matchstr src_ip:%s,dst_ip:%s' % (self.priority1,self.source_ip_subnet1,self.dst_ip_subnet1))
        self.step.genStep('Set default opt rule')
        self.spsessions[0].execute('qos-map map1 %s set traffic-class 1 lan-qos trust-lan wan-qos trust-lan' % self.priority1)

    def updateQoSPolicy(self):
        self.step.genStep('Update QoS policy,change the Destination IP/Subnet to the tgb.eth2 IP/Subnet %s' % self.dst_ip_subnet2)
        self.spsessions[0].execute("qos-map map1 %s match matchstr src_ip:%s,dst_ip:%s" % (self.priority1,self.source_ip_subnet1,self.dst_ip_subnet2))

    def test_FlowReclassificationWorksWithQosPolicyDestIPSubnetChanged(self):
        """
        Preconditions:
        1. Disable 'IP Id auto optimization' for ICMP flow reclassification
        Steps:
        1. Check the Auto Flow Re-Classify period is 60 seconds on SPA by default.
        2. Add a QoS policy priority with priority 10,use tga.eth1 ip as Source IP/Subnet,tgb.eth1 ip as Destination IP/Subnet.
        3. Generate Traffic :ICMP
        4. Check the flow's QoS policy Priority is '10'.
        5. Update QoS policy,change the Destination IP/Subnet to the tgb.eth2 IP/Subnet.
        6. Verify the flow's QoS priority in map after Flows Reclassification is: 'default'.
        """
        self.systemVxoaAutoFlowReclassificationTemp()
