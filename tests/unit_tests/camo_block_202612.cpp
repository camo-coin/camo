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

// CAMO: block 202612 is an ordinary block. Monero hardcoded the proof-of-work hash and the block id of its own block
// 202612; on CAMO the first would have made that block free to mine (or impossible, halting the chain). Both
// exceptions are removed: these tests fail if either comes back.

#include "gtest/gtest.h"
#include "serialization/string.h"
#include "cryptonote_basic/cryptonote_format_utils.h"
#include "cryptonote_core/cryptonote_tx_utils.h"
#include "string_tools.h"

namespace
{
  cryptonote::block make_block(uint64_t height)
  {
    cryptonote::block b = AUTO_VAL_INIT(b);
    b.major_version = 16;
    b.minor_version = 16;
    b.timestamp = 1797357600 + height * 60;
    b.nonce = 12345;
    b.miner_tx.version = 2;
    b.miner_tx.unlock_time = height + 60;
    cryptonote::txin_gen in;
    in.height = height;
    b.miner_tx.vin.push_back(in);
    return b;
  }
}

TEST(camo_block_202612, real_pow_hash)
{
  crypto::hash monero_longhash_202612;
  ASSERT_TRUE(epee::string_tools::hex_to_pod("84f64766475d51837ac9efbef1926486e58563c95a19fef4aec3254f03000000", monero_longhash_202612));
  const crypto::hash seed = crypto::null_hash;
  for (uint64_t height: {202611, 202612, 202613})
  {
    const cryptonote::block b = make_block(height);
    crypto::hash longhash, expected;
    ASSERT_TRUE(cryptonote::get_block_longhash(NULL, b, longhash, height, &seed, 1));
    cryptonote::get_altblock_longhash(b, expected, seed);   // plain RandomX over the hashing blob
    ASSERT_EQ(longhash, expected) << "height " << height;
    ASSERT_NE(longhash, monero_longhash_202612) << "height " << height;
  }
}

TEST(camo_block_202612, plain_block_id)
{
  const cryptonote::block b = make_block(202612);
  crypto::hash id, expected;
  ASSERT_TRUE(cryptonote::calculate_block_hash(b, id));
  ASSERT_TRUE(cryptonote::get_object_hash(cryptonote::get_block_hashing_blob(b), expected));
  ASSERT_EQ(id, expected);
}
