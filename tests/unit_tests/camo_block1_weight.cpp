// Copyright (c) 2026, The CAMO Project
// BSD-3-Clause, see LICENSE.
//
// Block 1 (the allocation block) skips get_block_reward(), where block weight is normally capped. Its coinbase extra
// is replaced before the allocation hash check, so a padded block 1 matched the published allocation. This checks
// that the padded block still matches (the reason the limit is needed) and that the new limit refuses it, while the
// real allocation coinbase passes.
#include "gtest/gtest.h"
#include "cryptonote_basic/cryptonote_format_utils.h"
#include "cryptonote_core/blockchain.h"
#include "cryptonote_core/camo_allocation.h"
#include "string_tools.h"

namespace
{
  cryptonote::transaction allocation_tx(cryptonote::network_type nettype)
  {
    cryptonote::blobdata blob;
    cryptonote::transaction tx;
    EXPECT_TRUE(epee::string_tools::parse_hexstr_to_binbuff(std::string(camo::allocation_tx_hex(nettype)), blob));
    EXPECT_TRUE(cryptonote::parse_and_validate_tx_from_blob(blob, tx));
    return tx;
  }
}

TEST(camo_block1_weight, real_allocation_passes)
{
  for (auto nettype: {cryptonote::MAINNET, cryptonote::TESTNET, cryptonote::STAGENET})
  {
    const cryptonote::transaction tx = allocation_tx(nettype);
    const uint64_t weight = cryptonote::get_transaction_weight(tx);
    EXPECT_LT(weight, 1000u);
    EXPECT_TRUE(cryptonote::Blockchain::camo_block1_size_ok(weight, tx.extra.size()));
  }
}

TEST(camo_block1_weight, padded_block1_refused)
{
  const cryptonote::transaction expected = allocation_tx(cryptonote::MAINNET);
  cryptonote::transaction padded = expected;
  // the published tx public key stays first; then 2 MB of padding fields (tag 0 + zeros)
  padded.extra.insert(padded.extra.end(), 2 * 1024 * 1024, 0);
  padded.invalidate_hashes();

  // what validate_miner_transaction compares: extra replaced, then hash + first tx public key
  cryptonote::transaction candidate = padded;
  candidate.extra = expected.extra;
  candidate.invalidate_hashes();
  EXPECT_EQ(cryptonote::get_transaction_hash(candidate), cryptonote::get_transaction_hash(expected));
  EXPECT_EQ(cryptonote::get_tx_pub_key_from_extra(padded), cryptonote::get_tx_pub_key_from_extra(expected));

  const uint64_t weight = cryptonote::get_transaction_weight(padded);
  EXPECT_GT(weight, 2000000u);
  EXPECT_FALSE(cryptonote::Blockchain::camo_block1_size_ok(weight, padded.extra.size()));
}

TEST(camo_block1_weight, limits)
{
  EXPECT_TRUE(cryptonote::Blockchain::camo_block1_size_ok(CRYPTONOTE_BLOCK_GRANTED_FULL_REWARD_ZONE_V5, MAX_TX_EXTRA_SIZE));
  EXPECT_FALSE(cryptonote::Blockchain::camo_block1_size_ok(CRYPTONOTE_BLOCK_GRANTED_FULL_REWARD_ZONE_V5 + 1, 0));
  EXPECT_FALSE(cryptonote::Blockchain::camo_block1_size_ok(179, MAX_TX_EXTRA_SIZE + 1));
}
