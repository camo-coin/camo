// Copyright (c) 2026, The CAMO Project
// 
// All rights reserved.
// 
// Redistribution and use in source and binary forms, with or without modification, are
// permitted provided that the following conditions are met:
// 
// 1. Redistributions of source code must retain the above copyright notice, this list of
//    conditions and the following disclaimer.
// 
// 2. Redistributions in binary form must reproduce the above copyright notice, this list
//    of conditions and the following disclaimer in the documentation and/or other
//    materials provided with the distribution.
// 
// 3. Neither the name of the copyright holder nor the names of its contributors may be
//    used to endorse or promote products derived from this software without specific
//    prior written permission.
// 
// THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY
// EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF
// MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL
// THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
// SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO,
// PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
// INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT,
// STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF
// THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

// CAMO: a node whose block fails a checkpoint rolls back to a couple of blocks before it. CAMO checkpoints block 1,
// where the old `height - 2` wrapped to UINT64_MAX and the rollback did nothing: a node on a fork stayed there.

#include <cstdint>
#include <limits>
#include "gtest/gtest.h"
#include "cryptonote_core/blockchain.h"

TEST(camo_checkpoint_rollback, never_wraps_and_keeps_genesis)
{
  EXPECT_EQ(cryptonote::checkpoint_rollback_height(1), 1u);
  EXPECT_EQ(cryptonote::checkpoint_rollback_height(2), 1u);
  EXPECT_EQ(cryptonote::checkpoint_rollback_height(0), 1u);
}

TEST(camo_checkpoint_rollback, keeps_monero_rule_above_block_two)
{
  EXPECT_EQ(cryptonote::checkpoint_rollback_height(3), 1u);
  EXPECT_EQ(cryptonote::checkpoint_rollback_height(9000), 8998u);
  const uint64_t big = std::numeric_limits<uint64_t>::max();
  EXPECT_EQ(cryptonote::checkpoint_rollback_height(big), big - 2);
}
