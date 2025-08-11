# -*- coding: utf-8 -*-

# SPDX-License-Identifier: GPL-3.0
#
# Title: Simple user error
# Author: Joel Lehtonen

class UserError(Exception):
    """Exception caused by bad command line arguments or so"""

    def __init__(self, message=None):
        self.message = message
        super().__init__(self.message)
