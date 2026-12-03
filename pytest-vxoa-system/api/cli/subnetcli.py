import re
class SubnetCli(object):
    """
    Used to check subnet parameters from cli.
    """

    def verifySubnetSharingEnabled(self, spsession):
        """
        :param spsession: session for appliance
        :return: True if subnet sharing is enabled, else False
        """
        output = spsession.execute("show subnet")
        lines = output.split("\r\n")
        auto_subnet_line = None
        add_local_line = None
        for i in range(len(lines)):
            if 'Auto-subnet' in lines[i]:
                auto_subnet_line = lines[i]
            if 'Add-local' in lines[i]:
                add_local_line = lines[i]
        if "enabled" in auto_subnet_line and "enabled" in add_local_line:
            return True
        else:
            return False