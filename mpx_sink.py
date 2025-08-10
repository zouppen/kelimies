# -*- coding: utf-8 -*-

#
# SPDX-License-Identifier: GPL-3.0
#
# Title: MPX sink
# Author: Joel Lehtonen
# Description: Extracts MPX and signal strength of a broadcast FM channel
# GNU Radio version: 3.10.11.0

from gnuradio import gr, analog, blocks
import math
import redsea

class blk(gr.hier_block2):
    def __init__(self, samp_rate, mpx_file, sig_file, redsea_fixed_payload, use_redsea, opts, target):
        super().__init__(
            "MPX sink",
            gr.io_signature(1, 1, gr.sizeof_gr_complex*1),
            gr.io_signature(0, 0, 0),
        )

        # Internal flags
        is_dull = True
        demodulate = False

        # Static blocks and connections
        skip_garbage = blocks.skiphead(gr.sizeof_gr_complex*1, int(opts.skip*samp_rate))
        fm_demod = analog.quadrature_demod_cf(1/math.pi)
        self.connect((self, 0), (skip_garbage, 0))

        # Calculate magnitude only if wanted
        if sig_file is not None:
            is_dull = False

            sig_sink = blocks.wavfile_sink(
                sig_file,
                1,
                samp_rate,
                blocks.FORMAT_WAV,
                blocks.FORMAT_PCM_16,
                False
            )
            to_mag = blocks.complex_to_mag(1)
            self.connect((skip_garbage, 0), (to_mag, 0))
            self.connect((to_mag, 0), (sig_sink, 0))

        # Want to store the MPX
        if mpx_file is not None:
            demodulate = True
            is_dull = False

            mpx_sink = blocks.wavfile_sink(
                mpx_file,
                1,
                samp_rate,
                blocks.FORMAT_WAV,
                blocks.FORMAT_PCM_16,
                False
            )
            self.connect((fm_demod, 0), (mpx_sink, 0))

        if use_redsea:
            demodulate = True
            is_dull = False

            # OBS! Keep Redsea always in self._rds_decoder or it WILL
            # get garbage-collected, causing a segmentation fault!

            short_conv = blocks.float_to_short(1, 2**15)
            self._rds_decoder = redsea.blk(
                fixed_payload=redsea_fixed_payload,
                command=opts.redsea_path,
                rate=samp_rate)
            self.connect((fm_demod, 0), (short_conv, 0))
            self.connect((short_conv, 0), (self._rds_decoder, 0))
            self.msg_connect((self._rds_decoder, 'rds'), (target, 'pdus'))

        # Need for decoding FM
        if demodulate:
            # FM demod desired
            self.connect((skip_garbage, 0), (fm_demod, 0))

        if is_dull:
            # Oh wow you are not doing anything with the data?
            raise Exception("Nothing to do with the channel data. Give at least one action!")
